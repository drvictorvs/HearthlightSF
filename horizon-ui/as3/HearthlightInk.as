package
{
   import flash.display.DisplayObject;
   import flash.display.Graphics;
   import flash.display.Sprite;
   import flash.geom.ColorTransform;
   import flash.geom.Rectangle;

   /**
    * Hearthlight's pen for Horizon UI. Horizon draws its cards and its settings window by script, as flat rounded boxes. Its drawing functions are given one of these in place of a
    * sprite's own Graphics. It passes everything on, except for the boxes that stand for a card, a button or a field: a painted piece takes their place.
    * The host gets two children at the bottom: the pieces, and a sprite on top of them that takes the rest of the drawing, so that nothing of it is covered.
    */
   public class HearthlightInk
   {
      private static const BRASS:uint = 0xE2AE5E;
      /** the two dark grounds that Horizon uses for boxes outside the card colours, after look.py has warmed them */
      private static const GROUND:uint = 0x161A1B;
      private static const GROUND2:uint = 0x1A1714;

      /** the last pens that were made. Horizon takes the children off some of its sprites for every redraw; the pen and its pieces are used again then */
      private static var pens:Array = [];
      private static var turn:int = 0;
      /** the colours of the settings window, and whether the card colour is the first one, which stands for Hearthlight's own materials */
      private static var T:Object = null;
      private static var painted:Boolean = true;
      /** the last box that got a piece with a rim of its own: a ring that Horizon draws round the same box is left out */
      private static var boxX:Number = -1;
      private static var boxY:Number = -1;
      private static var boxW:Number = -1;
      private static var boxH:Number = -1;

      private var host:Sprite;
      private var under:Sprite;
      private var ink:Sprite;
      private var g:Graphics;
      private var page:Boolean;
      private var list:Boolean = false;
      private var parts:Boolean = false;
      private var strip:Boolean = false;
      private var stepY:Number = -1;
      private var stepH:Number = 0;
      private var lineA:Number = 0;
      private var lineC:uint = 0;
      private var lineW:Number = 0;
      private var lastW:Number = -1;
      private var lastH:Number = -1;
      private var used:int = 0;
      private var open:Boolean = false;
      private var color:uint = 0;
      private var opacity:Number = 1;
      /** the glass tubes that lie over the drawing: [x, y, width, height, grown by] of each, and how many of the ink's children they use */
      private var tubes:Array = [];
      private var lids:int = 0;
      /** the boost pack's tube stays cold while it is empty or its liquid is red */
      private var cold:Boolean = false;

      public function HearthlightInk(s:Sprite, asPage:Boolean)
      {
         super();
         host = s;
         page = asPage;
         under = new HearthlightInkGround(this);
         ink = new Sprite();
         under.mouseEnabled = under.mouseChildren = false;
         ink.mouseEnabled = ink.mouseChildren = false;
         g = ink.graphics;
      }

      /** the pen of a card */
      public static function card(s:*) : *
      {
         return pen(s,false);
      }

      /** the pen of a meter: the compact strips' bars, 3 high and with a track in a colour of its own, become tubes too */
      public static function meter(s:*) : *
      {
         var p:* = pen(s,false);
         if(p is HearthlightInk)
         {
            p.strip = true;
         }
         return p;
      }

      /** the pen of the settings window and its layers */
      public static function sheet(s:*) : *
      {
         return pen(s,true);
      }

      private static function pen(s:*, asPage:Boolean) : *
      {
         var host:Sprite = s as Sprite;
         if(host == null)
         {
            return s == null ? null : s.graphics;
         }
         var i:int = pens.length;
         var p:HearthlightInk = null;
         while(--i >= 0)
         {
            p = pens[i] as HearthlightInk;
            if(p.host == host)
            {
               break;
            }
         }
         if(i < 0)
         {
            i = Math.min(4,host.numChildren);
            p = null;
            while(--i >= 0 && p == null)
            {
               var c:HearthlightInkGround = host.getChildAt(i) as HearthlightInkGround;
               p = c == null ? null : c.pen as HearthlightInk;
            }
            if(p == null)
            {
               p = new HearthlightInk(host,asPage);
            }
            pens[turn] = p;
            turn = (turn + 1) % 96;
         }
         if(p.under.parent != host)
         {
            p.clear();
            host.addChildAt(p.under,0);
            host.addChildAt(p.ink,1);
         }
         return p;
      }

      /** the pen of a row in a list: the box of the chosen one becomes a plate */
      public static function row(s:*) : *
      {
         var p:* = pen(s,false);
         if(p is HearthlightInk)
         {
            p.list = true;
         }
         return p;
      }

      // ---- the ship builder: its kit has one fixed colour for each part, and look.py gives each of them a warm one that stands for its material ----
      private static const KIT_HEAD:uint = 0x1D1915;
      private static const KIT_FIELD:uint = 0x120E0B;
      private static const KIT_CHOSEN:uint = 0x4A2618;
      private static const KIT_BUTTON:uint = 0x2E2018;

      /** the pen of a ship builder panel */
      public static function kit(s:*) : *
      {
         var p:* = pen(s,false);
         if(p is HearthlightInk)
         {
            p.parts = true;
         }
         return p;
      }

      /** a ship builder panel: shadow and ground */
      public static function kitCard(to:*, x:Number, y:Number, w:Number, h:Number, r:Number, alpha:Number) : void
      {
         var s:* = to is HearthlightInk ? to.under.graphics : to;
         var i:int = 0;
         while(i < 5)
         {
            box(s,x - i * 0.8,y + 2 + i * 1.6,w + i * 1.6,h + i * 0.6,(r + i) * 2,0,0.07);
            i++;
         }
         block(to,x,y,w,h,r,GROUND,alpha,-1,-1);
      }

      /** one step of a power meter in the ship list: a bead of glass, like the ones in the builder's own power panel */
      public static function bead(to:*, x:Number, y:Number, w:Number, h:Number, r:Number, col:uint, a:Number) : void
      {
         var s:* = to is HearthlightInk ? to.g : to;
         if(HearthlightLook.PLAIN)
         {
            box(s,x,y,w,h,r * 2,col,a);
            return;
         }
         glass(s,x,y + h * 0.1,w,h * 0.8,col);
      }

      /** whether a thin line in no colour of its own would run over the rim of the last piece */
      public static function edged(to:*, x:Number, y:Number, w:Number, h:Number, col:uint) : Boolean
      {
         return to is HearthlightInk && col != BRASS && Math.abs(w - to.lastW) < 2.5 && Math.abs(h - to.lastH) < 2.5;
      }

      private function part(x:Number, y:Number, w:Number, h:Number) : Boolean
      {
         var kind:Class = null;
         if(w < 24 || h < 16 || HearthlightLook.PLAIN)
         {
            return false;
         }
         if(color == KIT_FIELD && h >= 60 && w >= 60 && opacity > 0.4)
         {
            put(HearthlightDark,x,y,w,h,opacity);      // a sunken sheet; the pieces on it have to stay on top
            lastW = w;
            lastH = h;
            return true;
         }
         if(opacity < 0.85)
         {
            return false;
         }
         if(color == GROUND)
         {
            if(w < 260 || h < 120)
            {
               return false;
            }
            box(under.graphics,x + 3,y + 3,w - 6,h - 6,12,GROUND,1);
            kitCard(this,x,y,w,h,10,1);      // a window that is a plain sheet instead of a card
            return true;
         }
         if(color == KIT_HEAD)
         {
            kind = HearthlightDark;
         }
         else if(color == KIT_FIELD && h < 60)
         {
            kind = HearthlightWell;
         }
         else if(color == KIT_CHOSEN)
         {
            kind = HearthlightPlate;
         }
         else if(color == KIT_BUTTON)
         {
            kind = HearthlightPlateLow;
         }
         else if(color == BRASS && h < 60)
         {
            kind = HearthlightLeaf;
         }
         if(kind == null)
         {
            return false;
         }
         put(kind,x,y,w,h,1);
         lastW = w;
         lastH = h;
         return true;
      }

      /** whether a painted rim is under this pen already */
      public static function rimmed(p:*) : Boolean
      {
         return p is HearthlightInk && p.used > 0;
      }

      /** the pieces go back to the bottom, after a child has been put there */
      public static function sink(host:Sprite) : void
      {
         pour(host);
         var i:int = 0;
         while(host != null && i < pens.length)
         {
            var p:HearthlightInk = pens[i] as HearthlightInk;
            if(p.host == host && p.under.parent == host)
            {
               host.setChildIndex(p.ink,0);
               host.setChildIndex(p.under,0);
            }
            i++;
         }
      }

      public static function theme(colors:Object, cardColor:int) : Object
      {
         T = colors;
         painted = cardColor == 0 && !colors.lt;
         return colors;
      }

      /** whether a ring round this box would be drawn over a painted rim */
      public static function ringed(x:Number, y:Number, w:Number, h:Number) : Boolean
      {
         return Math.abs(x - boxX) < 1.5 && Math.abs(y - boxY) < 1.5 && Math.abs(w - boxW) < 2.5 && Math.abs(h - boxH) < 2.5;
      }

      // ---- cards ----

      /** the ground of a card. fill and tint are Horizon's colours, shadow the strength of each of its four shadow steps */
      public static function panel(to:*, w:Number, h:Number, r:Number, fill:uint, alpha:Number, tint:int, edge:int, shadow:Number, light:Boolean, own:Boolean) : void
      {
         var p:HearthlightInk = to as HearthlightInk;
         var s:* = p == null ? to : p.under.graphics;
         var i:int = 0;
         var rr:Number = Math.min(r,h / 2);
         if(p != null)
         {
            s.clear();
         }
         while(i < 4 && shadow > 0)
         {
            s.beginFill(0,shadow);
            s.drawRoundRect(-1 - i,2 - i * 0.5,w + 2 + i * 2,h + 1 + i * 2,(rr + i) * 2,(rr + i) * 2);
            s.endFill();
            i++;
         }
         if(p == null || HearthlightLook.PLAIN)
         {
            s.lineStyle(1,edge >= 0 ? uint(edge) : (light ? 0x0E1E1C : BRASS),edge >= 0 ? 0.6 : (light ? 0.24 : 0.45),true,"none");
            s.beginFill(tint >= 0 ? uint(tint) : fill,alpha);
            s.drawRoundRect(0.5,0.5,w - 1,h - 1,rr * 2,rr * 2);
            s.endFill();
            s.lineStyle();
            return;
         }
         p.ground(0,0,w,h,tint >= 0 ? uint(tint) : fill,alpha,own && tint < 0);
         if(edge >= 0 && uint(edge) != BRASS)
         {
            ring(p.g,2,2,w - 4,h - 4,8,1.6,uint(edge),0.85);
         }
      }

      /** the ground of a card of Horizon's other menus, with the stripe down its side (acc, or -1) and a ring in a colour that means something (edge, or -1) */
      public static function block(to:*, x:Number, y:Number, w:Number, h:Number, r:Number, fill:uint, alpha:Number, acc:int, edge:int) : void
      {
         var p:HearthlightInk = to as HearthlightInk;
         var s:* = p == null ? to : p.g;
         var rr:Number = Math.min(r * 2,h);
         var flat:Boolean = p == null || HearthlightLook.PLAIN;
         s.lineStyle();
         if(flat)
         {
            box(s,x,y,w,h,rr,fill,alpha);
            ring(s,x + 0.5,y + 0.5,w - 1,h - 1,rr,1,edge >= 0 ? uint(edge) : (bright(fill) ? 0x0E1E1C : BRASS),edge >= 0 ? 0.7 : 0.45);
         }
         else
         {
            p.ground(x,y,w,h,fill,alpha,fill == GROUND);
            p.lastW = w;
            p.lastH = h;
            if(edge >= 0 && uint(edge) != BRASS)
            {
               ring(s,x + 2,y + 2,w - 4,h - 4,10,1.6,uint(edge),0.85);
            }
         }
         if(acc >= 0 && h > 30)
         {
            box(s,x + (flat ? 0 : 6),y + Math.min(14,h * 0.24),3,h - 2 * Math.min(14,h * 0.24),3,uint(acc),1);
         }
      }

      /** the fill closes the path: the game leaves out the last side of a box that is only a line */
      private static function ring(s:*, x:Number, y:Number, w:Number, h:Number, r:Number, t:Number, col:uint, a:Number) : void
      {
         s.lineStyle(t,col,a,true,"none");
         s.beginFill(col,0.004);
         s.drawRoundRect(x,y,w,h,r,r);
         s.endFill();
         s.lineStyle();
      }

      private static function bright(c:uint) : Boolean
      {
         return (c >> 16 & 255) * 0.3 + (c >> 8 & 255) * 0.59 + (c & 255) * 0.11 > 140;
      }

      private static function glass(to:*, x:Number, y:Number, w:Number, h:Number, col:uint) : void
      {
         box(to,x,y,w,h,h,col,1);
         if(h >= 5 && w > h)
         {
            box(to,x + h * 0.3,y + h * 0.62,w - h * 0.6,h * 0.3,h * 0.3,0,0.2);
            box(to,x + h * 0.3,y + h * 0.14,w - h * 0.6,h * 0.26,h * 0.26,0xFFFFFF,0.42);
         }
      }

      private static function box(to:*, x:Number, y:Number, w:Number, h:Number, r:Number, col:uint, a:Number) : void
      {
         to.beginFill(col,a);
         to.drawRoundRect(x,y,w,h,r,r);
         to.endFill();
      }

      /** leather and brass for Hearthlight's own colour, dyed leather for any other */
      private function ground(x:Number, y:Number, w:Number, h:Number, col:uint, a:Number, own:Boolean) : void
      {
         if(own)
         {
            put(h <= 46 ? HearthlightCardLow : (w >= 700 && h >= 400 ? HearthlightCardWide : (h > 190 ? HearthlightCardTall : HearthlightCard)),x,y,w,h,a);
            return;
         }
         var p:HearthlightPiece = put(HearthlightHide,x,y,w,h,a);
         // the hide is painted in a middle grey: 0x9A
         p.transform.colorTransform = new ColorTransform((col >> 16 & 255) / 154,(col >> 8 & 255) / 154,(col & 255) / 154,a);
         put(HearthlightRim,x,y,w,h,Math.min(1,a * 1.2));
      }

      private function put(kind:Class, x:Number, y:Number, w:Number, h:Number, a:Number) : HearthlightPiece
      {
         return lay(under,used++,kind,x,y,w,h,a);
      }

      private static function lay(on:Sprite, at:int, kind:Class, x:Number, y:Number, w:Number, h:Number, a:Number) : HearthlightPiece
      {
         var p:HearthlightPiece = at < on.numChildren ? on.getChildAt(at) as HearthlightPiece : null;
         if(p != null && !(p is kind))
         {
            on.removeChild(p);
            p = null;
         }
         if(p == null)
         {
            p = new kind() as HearthlightPiece;
            on.addChildAt(p,at);
         }
         p.fit(x,y,w,h);
         p.alpha = Math.max(0,Math.min(1,a));
         p.visible = true;
         return p;
      }

      // ---- signs: Hearthlight's modelled icons in place of the flat ones ----

      /**
       * Lays the picture that stands for a flat icon, with its middle at x, y; k is Horizon's own scale for the icon and col its colour. HearthlightSigns has the list, written by look.py.
       * Says no where there is none, or where Horizon draws on something that isn't a pen: then the flat one is drawn.
       */
      public static function sign(to:*, kind:String, x:Number, y:Number, k:Number, a:Number, col:uint) : Boolean
      {
         var p:HearthlightInk = to as HearthlightInk;
         if(p == null || HearthlightLook.PLAIN)
         {
            return false;
         }
         var s:Array = HearthlightSigns.LIST[kind] as Array;
         if(s == null)
         {
            s = HearthlightSigns.LIST[kind + hue(col)] as Array;
         }
         if(s == null)
         {
            s = HearthlightSigns.LIST[kind.substr(0,2)] as Array;      // what Horizon draws for a name it doesn't know
         }
         if(s == null)
         {
            return false;
         }
         var size:Number = s[1] * k;
         var L:Array = HearthlightSigns.ART[s[0]] as Array;
         var i:int = 0;
         while(i < L.length - 1 && L[i][0] < size * 0.84)
         {
            i++;
         }
         x += s[2] * k;
         y += s[3] * k;
         if(s.length > 4)
         {
            box(p.g,x - s[4] * k,y - s[4] * k,2 * s[4] * k,2 * s[4] * k,2 * s[4] * k,col,a);      // a stone in a colour of the player's choice, under clear glass
         }
         lay(p.ink,p.lids++,L[i][1] as Class,x - L[i][2] * size / 2,y - L[i][3] * size / 2,L[i][2] * size,L[i][3] * size,a);
         return true;
      }

      /** the same for a sprite that holds nothing but the icon. 'keep': it has a disc of its own under the icon, which stays */
      public static function sole(s:Sprite, kind:String, x:Number, y:Number, k:Number, a:Number, col:uint, keep:Boolean) : Boolean
      {
         if(s == null || HearthlightLook.PLAIN)
         {
            return false;
         }
         var p:HearthlightInk = pen(s,false) as HearthlightInk;
         p.clear();
         if(!sign(p,kind,x,y,k,a,col))
         {
            return false;
         }
         if(!keep)
         {
            s.graphics.clear();
         }
         return true;
      }

      public static function arms(host:Sprite, flat:DisplayObject, weapon:String, box:Rectangle) : void
      {
         HearthlightArms.over(host,flat,weapon,box);
      }

      /** what a colour says on the scanner: blue for the player's own ship, violet for a companion's, grey for what isn't known yet, and warm for everything else */
      private static function hue(c:uint) : String
      {
         var r:int = c >> 16 & 255;
         var g:int = c >> 8 & 255;
         var b:int = c & 255;
         var most:int = Math.max(r,g,b);
         return b > r + 32 && g >= r ? ":blue" : (b > g + 20 ? ":violet" : (most < 0xD0 && most - Math.min(r,g,b) < 0x48 ? ":grey" : ":warm"));
      }

      // ---- bars: Hearthlight's glass tube in brass over the liquid that Horizon draws ----

      /** the colour of health and oxygen, as on Hearthlight's own HUD. Warnings keep their colours */
      public static function liquid(col:uint) : uint
      {
         return col == 0xA3C77F || col == 0x86B9CB ? 0xF7E2B6 : col;
      }

      /** Horizon draws a bar as a pale see-through box and then one or more boxes of the same height on it, or as a row of such pairs */
      private function gauge(x:Number, y:Number, w:Number, h:Number) : Boolean
      {
         var t:Array = null;
         var i:int = tubes.length;
         var last:Array = i > 0 ? tubes[i - 1] as Array : null;
         var track:Boolean = opacity < 0.2 && (color == 0xFFFFFF || color == 0 || page && opacity > 0.13);
         if(strip && !HearthlightLook.PLAIN)
         {
            if(h == 7 && x < 0)
            {
               return true;      // the glow of a warning: the liquid has the colour
            }
            if(h == 3)
            {
               track = i == 0;
               y -= 1;
               h = 5;
            }
         }
         if(opacity > 0.85 && h == stepH && Math.abs(y - stepY) < 0.01 && w > 3)
         {
            var c:uint = color;
            opacity = 0.1;
            color = 0xFFFFFF;
            gauge(x,y,w,h);
            opacity = 1;
            color = c;
            i = tubes.length;
         }
         if(track && w >= (stepH > 0 ? 3 : 12))
         {
            if(HearthlightLook.PLAIN)
            {
               box(g,x - 1,y - 1,w + 2,h + 2,h + 2,BRASS,0.45);
               box(g,x,y,w,h,h,0x120D09,0.95);
               return true;
            }
            if(last != null && Math.abs(last[1] - y) < 0.6 && last[3] == h && x > last[0] + last[2] - 0.5 && x - last[0] - last[2] < 6)
            {
               var gap:Number = x - last[0] - last[2];
               last[2] = x + w - last[0];
               box(g,x - gap - 1,y - last[4],w + gap + 1,h + 2 * last[4],0,0x120D09,1);
               glassOver(last);
               collar(x - gap / 2,y - last[4],h + 2 * last[4]);
               return true;
            }
            t = [x,y,w,h,h >= 7 && h < 9 ? 1 : 0,lids,!cold];
            tubes.push(t);
            lids++;
            box(g,x - 1,y - t[4] - 0.5,w + 2,h + 2 * t[4] + 1,3,0x120D09,1);
            glassOver(t);
            if(w >= 200 && h < 9)
            {
               i = 1;
               while(i < 4)
               {
                  collar(x + w * i / 4,y - t[4],h + 2 * t[4]);
                  i++;
               }
            }
            return true;
         }
         while(--i >= 0)
         {
            t = tubes[i] as Array;
            if(Math.abs(t[1] - y) < 0.6 && Math.abs(t[3] - h) < 0.6 && x >= t[0] - 1 && x <= t[0] + t[2])
            {
               break;
            }
         }
         if(i >= 0)
         {
            w = Math.min(w,t[0] + t[2] - x);
            y -= t[4];
            h += 2 * t[4];
            // the blue glass takes most of a red away: it gets a stronger one
            box(g,x,y,w,h,2,!t[6] && (color >> 16 & 255) > 2 * (color >> 8 & 255) && (color >> 16 & 255) > 2 * (color & 255) ? 0xFF2A0C : lit(color),opacity);
            if(opacity > 0.85)
            {
               var seen:uint = lit(color);
               var blue:Boolean = (seen >> 16 & 255) + 20 < (seen & 255);
               if(t[6] == blue && (blue || (seen >> 8 & 255) > 0x80))
               {
                  t[6] = !blue;      // a cold colour gets the glass of the boost pack's tube, without the amber in it. Red goes with either
                  glassOver(t);
               }
               if(tubes.length == 1)
               {
                  cold = !t[6];
               }
               if(x + w < t[0] + t[2] - 2 && w > 3)
               {
                  box(g,x + w - 1.6,y,1.6,h,0,0xFFFFFF,0.4);      // the surface
               }
            }
            return true;
         }
         if(opacity > 0.85 && h >= 4 && h <= 10 && w > 11)
         {
            if(!HearthlightLook.PLAIN && !parts && !page && h >= 7 && color != BRASS)
            {
               box(g,x,y - 1,w,h + 2,2,lit(color),1);      // a second liquid in a tube that another sprite has drawn: carbon dioxide
               lay(ink,lids++,HearthlightGlaze,x,y - 1,w,h + 2,1);
               return true;
            }
            glass(g,x,y,w,h,color);
            return true;
         }
         return false;
      }

      /** on light cards Horizon draws bars in a darker shade. A tube has a dark bed on every card, so its liquid gets the light back */
      private function lit(col:uint) : uint
      {
         var k:Number = Math.max(col >> 16 & 255,col >> 8 & 255,col & 255);
         if(HearthlightLook.PLAIN || page || k >= 0xA0 || k < 8)
         {
            return col;
         }
         k = 0xF0 / k;
         return uint((col >> 16 & 255) * k) << 16 | uint((col >> 8 & 255) * k) << 8 | uint((col & 255) * k);
      }

      private function glassOver(t:Array) : void
      {
         var big:Boolean = t[3] >= 7;
         var a:Number = big ? HearthlightLook.TUBE_X : HearthlightLook.LOW_X;
         var b:Number = big ? HearthlightLook.TUBE_Y : HearthlightLook.LOW_Y;
         lay(ink,t[5],big ? (t[6] ? HearthlightTube : HearthlightTubeCold) : (t[6] ? HearthlightTubeLow : HearthlightTubeLowCold),t[0] - a,t[1] - t[4] - b,t[2] + 2 * a,t[3] + 2 * t[4] + 2 * b,1);
      }

      /** a gap that cuts a bar into steps: a brass band takes its place */
      public function notch(x:Number, y:Number, w:Number, h:Number) : void
      {
         if(HearthlightLook.PLAIN)
         {
            g.drawRect(x,y,w,h);
            return;
         }
         collar(x + w / 2,y,h);
      }

      /** the persuasion meter's fillings are sprites of their own, cut off by a scroll rectangle: they go into the card's tube */
      public static function pour(host:Sprite) : void
      {
         var i:int = 0;
         var to:HearthlightInk = null;
         if(host == null || HearthlightLook.PLAIN)
         {
            return;
         }
         while(i < host.numChildren)
         {
            var c:Sprite = host.getChildAt(i) as Sprite;
            i++;
            if(c == null || !c.visible || c.scrollRect == null || c.numChildren == 0 || !(c.getChildAt(0) is HearthlightInkGround))
            {
               continue;
            }
            var from:HearthlightInk = HearthlightInkGround(c.getChildAt(0)).pen as HearthlightInk;
            to = pen(host,false) as HearthlightInk;
            if(to.tubes.length == 0)
            {
               return;
            }
            var t:Array = to.tubes[0] as Array;
            to.color = from.color;
            to.opacity = from.opacity;
            to.gauge(t[0],t[1],c.scrollRect.width,t[3]);
            c.visible = false;
         }
      }

      /** the steps of a bar follow, at this place: the filled ones come without a track */
      public static function steps(p:*, y:Number, h:Number) : void
      {
         if(p is HearthlightInk && !HearthlightLook.PLAIN)
         {
            p.stepY = y;
            p.stepH = h;
         }
      }

      private function collar(x:Number, y:Number, h:Number) : void
      {
         lay(ink,lids++,HearthlightCollar,x - Math.max(h * 0.25,2.9),y - 0.3,Math.max(h * 0.5,5.8),h + 0.6,1);
      }

      // ---- the settings window: which piece a box gets, by the colour that Horizon fills it with ----

      private function piece(x:Number, y:Number, w:Number, h:Number) : Boolean
      {
         if(parts)
         {
            return part(x,y,w,h);
         }
         if(!page)
         {
            if(HearthlightLook.PLAIN)
            {
               return false;
            }
            if((color == GROUND || color == GROUND2) && opacity >= HearthlightLook.LEAST && w >= 60 && h >= 24)
            {
               ground(x,y,w,h,color,Math.min(1,opacity + 0.1),true);
               lastW = w;
               lastH = h;
               if(lineA >= 0.3 && lineC != 0xFFFFFF && lineC != BRASS)
               {
                  g.lineStyle();
                  ring(g,x + 2,y + 2,w - 4,h - 4,Math.min(h - 4,12),Math.max(1.6,lineW),lineC,lineA);
                  g.lineStyle(lineW,lineC,lineA,true,"none");
               }
               return true;
            }
            if(list && opacity > 0.08 && opacity < 0.3 && w > 120 && h > 20 && x < 2)
            {
               put(HearthlightPlate,x,y,w,h,1);
               return true;
            }
            // the faint white line round a card that has a painted rim now
            return opacity < 0.01 && lineA < 0.3 && Math.abs(w - lastW) < 2.5 && Math.abs(h - lastH) < 2.5;
         }
         if(T == null || w < 30 || h < 18 || HearthlightLook.PLAIN)
         {
            return false;
         }
         var a:Number = opacity;
         var p:HearthlightPiece = null;
         if(color == uint(T.fill) && a > 0.25 && w > 300 && h > 200)
         {
            if(a > 0.9 && used == 0)
            {
               box(under.graphics,x + 3,y + 3,w - 6,h - 6,12,color,1);
            }
            ground(x,y,w,h,color,a,painted);
         }
         else if(!painted)
         {
            return false;
         }
         else if(color == uint(T.fill) && a > 0.5)
         {
            if(h < 60)
            {
               put(HearthlightWell,x,y,w,h,1);
            }
            else
            {
               put(HearthlightDark,x - 6,y - 3,w + 1,h + 3,1);
            }
         }
         else if(color == uint(T.tile) && a > 0.2)
         {
            put(HearthlightDark,x - 2,y - 3,w + 4,h + 6,1);
         }
         else if(color == uint(T.mut) && a < 0.5)
         {
            p = put(HearthlightPlateLow,x,y,w,h,1);
            p.transform.colorTransform = a > 0.25 ? new ColorTransform(1.4,1.35,1.25,1) : new ColorTransform(1,1,1,255 / 256);
         }
         else if(color == uint(T.txt) && a < 0.1)
         {
            put(HearthlightDark,x,y,w,h,1);
         }
         else if(color == uint(T.acc) && a > 0.6)
         {
            p = put(HearthlightLeaf,x,y,w,h,1);
            p.transform.colorTransform = a > 0.95 ? new ColorTransform(1.12,1.12,1.1,1) : new ColorTransform(1,1,1,255 / 256);
         }
         else if(color == uint(T.acc) && a >= 0.1 && h < 60)
         {
            put(HearthlightPlate,x - 2,y - 2,w + 4,h + 4,1);
         }
         else
         {
            return false;
         }
         boxX = x;
         boxY = y;
         boxW = w;
         boxH = h;
         return true;
      }

      // ---- the rest goes on to the real thing ----

      private function begin() : void
      {
         if(open)
         {
            open = false;
            g.beginFill(color,opacity);
         }
      }

      public function clear() : void
      {
         var i:int = under.numChildren;
         while(--i >= 0)
         {
            under.getChildAt(i).visible = false;
         }
         used = 0;
         i = ink.numChildren;
         while(--i >= 0)
         {
            ink.getChildAt(i).visible = false;
         }
         lids = 0;
         tubes.length = 0;
         open = false;
         lastW = lastH = -1;
         lineA = 0;
         under.graphics.clear();
         g.clear();
      }

      public function beginFill(col:uint, a:Number = 1) : void
      {
         color = col;
         opacity = a;
         open = true;
      }

      public function endFill() : void
      {
         open = false;
         g.endFill();
      }

      public function lineStyle(... a) : void
      {
         lineW = a.length > 0 ? a[0] : 0;
         lineC = a.length > 1 ? a[1] : 0;
         lineA = a.length == 0 ? 0 : (a.length > 2 ? a[2] : 1);
         g.lineStyle.apply(g,a);
      }

      public function beginGradientFill(... a) : void
      {
         g.beginGradientFill.apply(g,a);
      }

      public function moveTo(x:Number, y:Number) : void
      {
         begin();
         g.moveTo(x,y);
      }

      public function lineTo(x:Number, y:Number) : void
      {
         begin();
         g.lineTo(x,y);
      }

      public function curveTo(a:Number, b:Number, x:Number, y:Number) : void
      {
         begin();
         g.curveTo(a,b,x,y);
      }

      public function drawRect(x:Number, y:Number, w:Number, h:Number) : void
      {
         if(open && parts && part(x,y,w,h))
         {
            open = false;
            return;
         }
         if(open && !parts && h >= 5 && h <= 7 && w >= 1 && gauge(x,y,w,h))
         {
            open = false;
            return;
         }
         begin();
         g.drawRect(x,y,w,h);
      }

      public function drawCircle(x:Number, y:Number, r:Number) : void
      {
         var t:Array = page && tubes.length > 0 && !HearthlightLook.PLAIN ? tubes[tubes.length - 1] as Array : null;
         if(open && t != null && r < 12 && Math.abs(y - t[1] - t[3] / 2) < 3 && x > t[0] - 4 && x < t[0] + t[2] + 4)
         {
            open = false;
            lay(ink,lids++,HearthlightKnob,x - r - 1,y - r - 1,2 * r + 2,2 * r + 2,1);      // the knob of a slider
            return;
         }
         begin();
         g.drawCircle(x,y,r);
      }

      public function drawEllipse(x:Number, y:Number, w:Number, h:Number) : void
      {
         begin();
         g.drawEllipse(x,y,w,h);
      }

      public function drawRoundRect(x:Number, y:Number, w:Number, h:Number, rw:Number, rh:Number = NaN) : void
      {
         if(open && piece(x,y,w,h))
         {
            open = false;
            return;
         }
         if(open && !page && w <= 4 && x == 0 && h > 20 && !HearthlightLook.PLAIN)
         {
            if(list)
            {
               open = false;
               return;
            }
            x = 6;       // the stripe down the side of a card stands inside the frame
            y += 4;
            h -= 8;
         }
         else if(open && h >= 3 && (h <= 10 || h < 14 && w > 60) && w > 3 && gauge(x,y,w,h))
         {
            open = false;
            return;
         }
         begin();
         g.drawRoundRect(x,y,w,h,rw,isNaN(rh) ? rw : rh);
      }
   }
}
