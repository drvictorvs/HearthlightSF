package
{
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.Graphics;
   import flash.display.Shape;
   import flash.display.Sprite;
   import flash.events.MouseEvent;
   import flash.geom.ColorTransform;
   import flash.text.TextField;
   import flash.text.TextFormat;

   /**
    * Hearthlight's look for Skill Menu UI Overhaul and for Fields of Expertise, which is built on it. The menu draws its panels, rows and gauges as flat shapes in its own sprites.
    * After it has drawn one, it calls the function here for that part: the flat drawing goes, and a painted piece is laid into the same sprite, behind everything else in it.
    */
   public class HearthlightSkin extends Sprite
   {
      private static const PRE:String = "hl_";
      private static const CREAM:uint = 0xFFEFD2;
      private static const BRASS:uint = 0xC79A58;
      private static const AMBER:uint = 0xFFB648;
      private static const INK:uint = 0x2A1708;
      private static const HEAD:Array = [HearthlightHead0,HearthlightHead1,HearthlightHead2,HearthlightHead3,HearthlightHead4,HearthlightHead5,HearthlightHead6];
      private static const SPINE:Array = [HearthlightSpine0,HearthlightSpine1,HearthlightSpine2,HearthlightSpine3,HearthlightSpine4,HearthlightSpine5,HearthlightSpine6];
      private static const BAND:Array = [HearthlightBand0,HearthlightBand1,HearthlightBand2,HearthlightBand3,HearthlightBand4];

      private static const METAL:Array = [null,HearthlightBronze,HearthlightSilver,HearthlightGold,HearthlightDiamond,HearthlightOnyx];

      public function HearthlightSkin()
      {
         super();
      }

      // ---- placing

      private static function piece(host:DisplayObjectContainer, slot:String, cls:Class, at:int, x:Number, y:Number, w:Number, h:Number) : HearthlightPiece
      {
         var p:HearthlightPiece = host.getChildByName(PRE + slot) as HearthlightPiece;
         if(p != null && !(p is cls))
         {
            host.removeChild(p);
            p = null;
         }
         if(p == null)
         {
            p = new cls() as HearthlightPiece;
            p.name = PRE + slot;
            host.addChildAt(p,Math.min(at,host.numChildren));
         }
         p.fit(x,y,w,h);
         return p;
      }

      private static function drop(host:DisplayObjectContainer, slot:String) : void
      {
         var p:DisplayObject = host.getChildByName(PRE + slot);
         if(p != null)
         {
            host.removeChild(p);
         }
      }

      private static function leaf(host:DisplayObjectContainer, slot:String, at:int) : Graphics
      {
         var s:Shape = host.getChildByName(PRE + slot) as Shape;
         if(s == null)
         {
            s = new Shape();
            s.name = PRE + slot;
            host.addChildAt(s,Math.min(at,host.numChildren));
         }
         return s.graphics;
      }

      /** the flat drawing goes, the area stays open to the mouse */
      private static function bare(host:Sprite, w:Number, h:Number) : void
      {
         host.graphics.clear();
         host.graphics.beginFill(0,0.001);
         host.graphics.drawRect(0,0,w,h);
         host.graphics.endFill();
      }

      private static function light(p:DisplayObject, k:Number) : void
      {
         p.transform.colorTransform = new ColorTransform(k,k,k,1);
      }

      /** lines and marks that have to lie on a piece, not under it */
      public static function pen(host:Sprite) : Graphics
      {
         var i:int = 0;
         while(i < host.numChildren && host.getChildAt(i) is HearthlightPiece)
         {
            i++;
         }
         return leaf(host,"pen",i);
      }

      /** the marks of one rank: over its background, under its lettering */
      public static function marks(host:Sprite) : Graphics
      {
         return leaf(host,"marks",host.numChildren);
      }

      private static function tube(host:Sprite, slot:String, at:int, x:Number, y:Number, w:Number, h:Number, value:Number, color:uint) : void
      {
         var g:Graphics = leaf(host,slot + "_fill",at);
         g.clear();
         g.beginFill(0x15100C,1);
         g.drawRect(x,y,w,h);
         g.endFill();
         if(value > 0)
         {
            g.beginFill(color,1);
            g.drawRect(x,y,w * Math.min(1,value),h);
            g.endFill();
         }
         piece(host,slot,w < 500 ? HearthlightTube : HearthlightTubeLong,host.getChildIndex(host.getChildByName(PRE + slot + "_fill")) + 1,x - 4,y - 2.6,w + 8,h + 5.2);
      }

      // ---- the menu's parts

      public static function panel(host:Sprite, w:Number, h:Number, tree:Boolean) : void
      {
         bare(host,w,h);
         piece(host,"panel",tree ? HearthlightTree : HearthlightOverview,0,-2,-2,w + 4,h + 4);
      }

      public static function head(host:Sprite, w:Number, category:int, search:Boolean) : void
      {
         piece(host,"head",HEAD[search ? 0 : Math.max(0,Math.min(6,category))],1,14,14,w - 28,44);
      }

      public static function band(host:Sprite, w:Number, h:Number, index:int, search:Boolean, color:uint) : void
      {
         host.graphics.clear();
         var p:HearthlightPiece = piece(host,"band",BAND[search ? 0 : Math.max(1,Math.min(4,index))],0,0,0,w,h);
         if(search)
         {
            p.transform.colorTransform = new ColorTransform((color >> 16 & 255) / 124,(color >> 8 & 255) / 124,(color & 255) / 124,1,10,9,8);
         }
      }

      public static function row(host:Sprite, category:int, chosen:Boolean, hover:Boolean, focus:Boolean, w:Number, h:Number) : void
      {
         bare(host,w,h);
         var p:HearthlightPiece = piece(host,"row",chosen ? HearthlightRowOpen : HearthlightRow,0,0,0,w,h);
         light(p,chosen ? (focus ? 1.08 : 0.86) : (hover ? 1.7 : 1.15));
         if(chosen)
         {
            drop(host,"spine");
         }
         else
         {
            piece(host,"spine",SPINE[Math.max(0,Math.min(6,category))],1,3,3,8,h - 6);
         }
      }

      public static function ticks(host:Sprite, w:Number, gap:Number) : void
      {
         var i:int = 0;
         while(i < 4)
         {
            piece(host,"tick" + i,HearthlightTubeShort,i,i * (w + gap) - 2.6,-2.6,w + 5.2,10.2);
            i++;
         }
      }

      public static function strip(host:Sprite, w:Number, from:Number, to:Number, value:Number) : void
      {
         bare(host,w,40);
         piece(host,"strip",HearthlightStrip,0,0,0,w,40);
         if(to > from + 20)
         {
            tube(host,"xp",1,from,17.5,to - from,5,value,AMBER);
         }
      }

      public static function points(host:Sprite, w:Number) : void
      {
         bare(host,w,30);
         piece(host,"box",HearthlightPlate,0,-2,-2,w + 4,34);
      }

      public static function search(host:Sprite, w:Number, hover:Boolean, typing:Boolean) : void
      {
         bare(host,w,30);
         light(piece(host,"box",typing ? HearthlightWellOn : HearthlightWell,0,-2,-2,w + 4,34),hover && !typing ? 1.5 : 1.12);
      }

      public static function arrow(host:Sprite, hover:Boolean, open:Boolean) : void
      {
         var d:Number = open ? -1 : 1;
         bare(host,30,30);
         piece(host,"box",hover ? HearthlightLeaf : HearthlightPlate,0,-2,-2,34,34);
         var g:Graphics = leaf(host,"arrow",1);
         g.clear();
         g.lineStyle(2.5,hover ? INK : CREAM,1);
         g.moveTo(15 - 3 * d,8);
         g.lineTo(15 + 4 * d,15);
         g.lineTo(15 - 3 * d,22);
         g.lineStyle();
      }

      /** the page of one skill: beside the tree, or over it */
      public static function detail(host:Sprite, w:Number, h:Number, beside:Boolean, category:int) : void
      {
         pen(host).clear();
         host.graphics.clear();
         host.graphics.beginFill(0x182026,1);
         host.graphics.drawRect(4,4,w - 8,h - 8);
         host.graphics.endFill();
         piece(host,"panel",beside ? HearthlightDetail : HearthlightTree,0,-2,-2,w + 4,h + 4);
         if(beside)
         {
            piece(host,"spine",SPINE[Math.max(0,Math.min(6,category))],1,16,18,8,44);
         }
         else
         {
            piece(host,"head",HEAD[Math.max(0,Math.min(6,category))],1,14,14,w - 28,44);
         }
      }

      public static function status(host:Sprite, x:Number, y:Number, w:Number, value:Number, color:uint) : void
      {
         tube(host,"status",host.numChildren,x + 4,y,w - 8,5,value,color == CREAM ? AMBER : color);
      }

      public static function rank(host:Sprite, w:Number, h:Number) : void
      {
         piece(host,"rank",HearthlightRank,0,2,2,w - 4,h - 4);
      }

      public static function buy(host:Sprite, w:Number, h:Number) : void
      {
         var p:HearthlightPiece = piece(host,"buy",HearthlightLeaf,0,0,0,w,h);
         light(p,0.9);
         host.addEventListener(MouseEvent.ROLL_OVER,function(e:MouseEvent):void
         {
            light(p,1.08);
         });
         host.addEventListener(MouseEvent.ROLL_OUT,function(e:MouseEvent):void
         {
            light(p,0.9);
         });
      }

      /** the card beside the pointer, and the board under the on-screen keys */
      public static function card(host:Sprite, w:Number, h:Number, category:int) : void
      {
         host.graphics.clear();
         piece(host,"card",HearthlightCard,0,-2,-2,w + 4,h + 4);
         if(category >= 0)
         {
            piece(host,"spine",SPINE[Math.max(0,Math.min(6,category))],1,10,12,6,22);
            var g:Graphics = pen(host);
            g.clear();
            g.beginFill(BRASS,0.45);
            g.drawRect(12,40,w - 24,1);
            g.endFill();
         }
      }

      public static function keys(list:Array, chosen:int) : void
      {
         var i:int = 0;
         while(i < list.length)
         {
            bare(list[i].clip,list[i].w,32);
            piece(list[i].clip,"key",i == chosen ? HearthlightPlate : HearthlightWell,0,i == chosen ? -2 : 0,i == chosen ? -2 : 0,list[i].w + (i == chosen ? 4 : 0),i == chosen ? 36 : 32);
            i++;
         }
      }

      /** the badge's outline under the pointer in amber, and the glow of a skill that is ready for its next rank in green; both are blue in the game's own file */
      public static function badge(patch:Object) : void
      {
         tone(patch["SkillHighlight_mc"] as DisplayObject,255,190,92);
         tone(patch["Highlight_mc"] as DisplayObject,143,208,110);
      }

      private static function tone(p:DisplayObject, r:int, g:int, b:int) : void
      {
         if(p != null)
         {
            p.transform.colorTransform = new ColorTransform(0,0,0,1,r,g,b,0);
         }
      }

      /** the plate behind the chosen skill, and a dimmer one under the pointer */
      public static function tiles(list:Array, chosen:int, hover:int, size:Number, focus:Boolean) : void
      {
         var i:int = 0;
         var ring:Sprite = null;
         while(i < list.length)
         {
            ring = list[i].ring as Sprite;
            if(i == chosen || i == hover)
            {
               ring.graphics.clear();
               light(piece(ring,"tile",HearthlightTile,0,0,0,size,size),i == chosen && focus ? 1.1 : (i == chosen ? 0.9 : 0.72));
            }
            else
            {
               drop(ring,"tile");
            }
            i++;
         }
      }

      // ---- what Fields of Expertise adds

      /** an empty layer for marks on a piece that is drawn afterwards */
      public static function fresh(host:Sprite) : Graphics
      {
         var g:Graphics = pen(host);
         g.clear();
         return g;
      }

      /** the bar on the right edge of a category: bronze, silver, gold, diamond, onyx */
      public static function metal(host:Sprite, grade:int, x:Number, y:Number, h:Number) : void
      {
         if(grade < 1)
         {
            drop(host,"metal");
         }
         else
         {
            piece(host,"metal",METAL[Math.min(5,grade)],1,x,y < 3 ? y + 3 : y,7,y < 3 ? h - 6 : h);
         }
      }

      /** the game's level patch beside the category's name: a little smaller, clear of the bar on its left, and in calmer enamel. Parts that the mod has coloured itself keep their colour */
      public static function level(list:Array, category:int) : void
      {
         var i:int = 0;
         var b:DisplayObjectContainer = list == null || category < 1 || category > list.length ? null : list[category - 1] as DisplayObjectContainer;
         if(b == null)
         {
            return;
         }
         b.x = 32.5;
         b.scaleX = b.scaleY = 0.19;
         while(i < b.numChildren)
         {
            if(b.getChildAt(i).transform.colorTransform.redMultiplier > 0.99)
            {
               b.getChildAt(i).transform.colorTransform = new ColorTransform(0.84,0.86,0.8,1);
            }
            i++;
         }
      }

      /** the way to the next level of the category */
      public static function gauge(host:Sprite, x:Number, y:Number, w:Number, percent:Number, color:uint) : void
      {
         tube(host,"gauge",0,x + 6,y,w - 14,4,percent / 100,color);
      }

      /** the buttons for the bonuses (three lines) and the log (three lines with bullets) */
      public static function icon(host:Sprite, hover:Boolean, on:Boolean, bullets:Boolean) : void
      {
         var i:int = 0;
         bare(host,30,30);
         light(piece(host,"box",hover || on ? HearthlightLeaf : HearthlightPlate,0,-2,-2,34,34),on && !hover ? 0.86 : 1);
         var g:Graphics = leaf(host,"icon",1);
         g.clear();
         g.beginFill(hover || on ? INK : CREAM,1);
         while(i < 3)
         {
            if(bullets)
            {
               g.drawRect(8,8.75 + i * 5.25,2.5,2);
               g.drawRect(12.5,8.75 + i * 5.25,9.5,2);
            }
            else
            {
               g.drawRect(8,8.75 + i * 5.25,14,2);
            }
            i++;
         }
         g.endFill();
      }

      /** the bonus button goes with the log button. Opened from the narrow layout, the log leaves the other one where it stood */
      public static function beside(bonus:Sprite, log:Sprite) : void
      {
         if(bonus != null)
         {
            bonus.x = log.x - 40;
         }
      }

      /** the page with the bonuses or the log, and the one that lies on it to choose a bonus */
      public static function page(host:Sprite, w:Number, h:Number, category:int) : void
      {
         detail(host,w,h,true,category);
         var g:Graphics = pen(host);
         g.beginFill(BRASS,0.45);
         g.drawRect(14,74,w - 28,1);
         g.endFill();
      }

      /** a button: 0 gold leaf, 1 dark (nothing to press), 2 mahogany */
      public static function action(host:Sprite, w:Number, style:int, hover:Boolean) : void
      {
         var cls:Class = style == 0 ? (w > 300 ? HearthlightLeafWide : HearthlightLeaf) : (style == 1 ? HearthlightWell : HearthlightPlate);
         bare(host,w,40);
         light(piece(host,"button",cls,0,0,0,w,40),style == 0 ? (hover ? 1.08 : 0.9) : (hover && style == 2 ? 1.3 : 1.05));
         ink(host,style == 0 ? INK : CREAM);
      }

      private static function ink(host:DisplayObjectContainer, color:uint) : void
      {
         var i:int = 0;
         var t:TextField = null;
         var f:TextFormat = null;
         while(i < host.numChildren)
         {
            t = host.getChildAt(i) as TextField;
            if(t != null)
            {
               f = t.defaultTextFormat;
               f.color = color;
               t.defaultTextFormat = f;
               t.setTextFormat(f);
            }
            else if(host.getChildAt(i) is DisplayObjectContainer)
            {
               ink(host.getChildAt(i) as DisplayObjectContainer,color);
            }
            i++;
         }
      }

      /** one bonus in the list to choose from */
      public static function option(host:Sprite, w:Number, chosen:Boolean, hover:Boolean) : void
      {
         bare(host,w,30);
         light(piece(host,"row",chosen ? HearthlightPlateWide : HearthlightWellWide,0,0,0,w,30),chosen ? 1.08 : (hover ? 1.7 : 1.1));
      }
   }
}
