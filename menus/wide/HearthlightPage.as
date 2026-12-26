package
{
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.Loader;
   import flash.display.MovieClip;
   import flash.display.Shape;
   import flash.events.Event;
   import flash.events.IOErrorEvent;
   import flash.geom.Rectangle;
   import flash.net.URLRequest;
   import scaleform.gfx.Extensions;

   /* The class of the clip that holds a menu's shaded page and its frame. On a screen wider than 16:9 it spreads
      itself and the menu around it over the width that can be seen. On 16:9 it changes nothing.

      The stage is always 1920 x 1080 units in the middle of the screen, so a wider screen shows places left of 0 and
      right of 1920. Clips that fade in with the menu's timeline must not be moved, or they lose the fade. So the whole
      menu goes to the left edge, and only what belongs to the middle or the right is moved back. */
   public class HearthlightPage extends MovieClip
   {
      /* The page grows by at most this much on each side, a little more than 24:10. On a 32:9 screen the list and
         the item card stay within sight. */
      private static const MOST:Number = 440;
      /* From here on the frame is drawn for wide screens. Below, the usual one is stretched by less than a tenth. */
      private static const DRAWN:Number = 90;
      private static const ART:String = "hearthlight_wide.swf";
      private static const ART_WIDTH:Number = 2580;

      private static const RIGHT:Array = ["ItemCard_mc", "EquippedItemCard_mc", "ButtonBar_mc", "PlayerStatus_mc"];
      private static const MIDDLE:Array = ["PreviewSceneRect_mc", "QuantityMenu_mc", "ConfirmWindow_mc", "LegendaryDetailCard_mc"];

      private var edge:Number = 0;      /* what can be seen beyond the stage, on each side */
      private var by:Number = 0;        /* how far the page goes into it */
      private var home:Object = {};
      private var last:Object = {};
      private var art:Loader = null;
      private var artReady:Boolean = false;
      private var beyond:Shape = null;
      private var sides:Shape = null;
      private var sidesFor:Number = 0;

      public function HearthlightPage()
      {
         super();
         addEventListener(Event.ENTER_FRAME, look);
      }

      private function look(e:Event):void
      {
         var r:Rectangle = Extensions.visibleRect;
         var w:Number = 0;
         if (r != null && r.height > 1078 && r.height < 1082 && r.width > 1924)
         {
            w = Math.round((r.width - 1920) * 10) / 20;      /* whole twips, so that positions read back as set */
         }
         if (w == 0 && edge == 0)
         {
            return;
         }
         if (w != edge)
         {
            edge = w;
            by = w < MOST ? w : MOST;
            spread();
         }
         if (name != "QuantityVignette_mc")
         {
            arrange();
         }
      }

      /* The page itself: four mirrored quarters of shade, and the frame over them. */
      private function spread():void
      {
         var i:int, q:DisplayObject, full:Number = 1920 + 2 * by;
         for (i = 0; i < 4; i++)
         {
            q = getChildAt(i);
            q.x = 960 + by;
            q.scaleX = (q.scaleX < 0 ? -1 : 1) * full / 1920;
         }
         getChildAt(4).scaleX = full / 1920;
         if (by > DRAWN && art == null)
         {
            art = new Loader();
            art.contentLoaderInfo.addEventListener(Event.COMPLETE, drawn);
            art.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, missing);
            art.load(new URLRequest(ART));
         }
         if (art != null)
         {
            art.scaleX = full / ART_WIDTH;
         }
         /* what is left beyond the frame, on a 32:9 screen */
         if (beyond == null)
         {
            beyond = new Shape();
            addChild(beyond);
         }
         beyond.graphics.clear();
         if (edge > by)
         {
            beyond.graphics.beginFill(0x0A0E11, 0.88);
            beyond.graphics.drawRect(by - edge, 0, edge - by, 1080);
            beyond.graphics.drawRect(full, 0, edge - by, 1080);
            beyond.graphics.endFill();
         }
         show();
      }

      private function drawn(e:Event):void
      {
         artReady = true;
         art.mouseEnabled = false;
         art.mouseChildren = false;
         addChild(art);
         show();
      }

      /* Without the picture the usual frame stays, stretched. */
      private function missing(e:IOErrorEvent):void
      {
      }

      private function show():void
      {
         var wide:Boolean = artReady && by > DRAWN;
         if (artReady)
         {
            art.visible = wide;
         }
         getChildAt(4).visible = !wide;
      }

      private function arrange():void
      {
         var menu:DisplayObjectContainer = parent, top:DisplayObject = parent, c:DisplayObjectContainer, n:String, i:int;
         if (menu == null || stage == null)
         {
            return;
         }
         while (top.parent != null && top.parent != stage && top.parent.parent != stage)
         {
            top = top.parent;
         }
         keep("top", top, -by);
         for each (n in RIGHT)
         {
            keep(n, menu.getChildByName(n), 2 * by);
         }
         for each (n in MIDDLE)
         {
            keep(n, menu.getChildByName(n), by);
         }
         /* the trader's credits fade in with the timeline, so their parts are moved */
         c = menu.getChildByName("VendorCreditsHeader_mc") as DisplayObjectContainer;
         if (c != null)
         {
            for (i = 0; i < c.numChildren; i++)
            {
               keep("credits" + i, c.getChildAt(i), 2 * by);
            }
         }
         /* the sheet that covers the inventory while it opens and closes */
         c = menu.getChildAt(0) as DisplayObjectContainer;
         if (c != null && c != this && c.getChildByName("Reveal_mc") != null)
         {
            keep("sheet", c.getChildByName("Reveal_mc"), by - edge);
            c.getChildByName("Reveal_mc").scaleX = (1920 + 2 * edge) / 1920;
         }
         shade(menu.getChildByName("LegendaryDetailCard_mc") as DisplayObjectContainer);
      }

      /* Holds a clip at its place in the menu plus d. If the menu puts it somewhere else, that is its new place. */
      private function keep(key:String, o:DisplayObject, d:Number):void
      {
         if (o == null)
         {
            return;
         }
         if (last[key] == undefined || o.x != last[key])
         {
            home[key] = o.x;
         }
         if (o.x != home[key] + d)
         {
            o.x = home[key] + d;
         }
         last[key] = o.x;
      }

      /* The dark sheet behind the legendary details is part of a 1920 wide picture; the same colour goes on beside it. */
      private function shade(card:DisplayObjectContainer):void
      {
         var r:Rectangle;
         if (card == null)
         {
            return;
         }
         if (sides == null)
         {
            sides = new Shape();
            card.addChildAt(sides, 0);
         }
         if (sidesFor != edge)
         {
            sidesFor = edge;
            r = card.getChildAt(1).getBounds(card);
            sides.graphics.clear();
            sides.graphics.beginFill(0x142028, 214 / 255);
            sides.graphics.drawRect(r.x - edge - 8, r.y, edge + 8, r.height);
            sides.graphics.drawRect(r.x + r.width, r.y, edge + 8, r.height);
            sides.graphics.endFill();
         }
      }
   }
}
