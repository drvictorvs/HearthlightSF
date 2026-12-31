package
{
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.Loader;
   import flash.display.MovieClip;
   import flash.display.Shape;
   import flash.events.Event;
   import flash.events.IOErrorEvent;
   import flash.net.URLRequest;

   /* The class of the clip around a menu's page picture: frame, shade and painted panels. On a screen wider than 16:9 the
      picture gives way to one drawn for such screens. That one comes in three pieces. The middle one stays where the
      menu's own parts are, so painted panels and what stands on them fit. The outer two reach to the edges of the screen.
      Nothing else in the menu moves. On 16:9 nothing changes.

      wide.py puts this clip around the picture and writes the name of the wide one into its first frame's label. */
   public class HearthlightFrame extends MovieClip
   {
      /* where the pieces meet, on the stage: whole pixels at 1080, 1440, 1600 and 2160 lines */
      private static const LEFT:Number = 42;
      private static const RIGHT:Number = 1878;
      /* from here on the wide picture is used. Below, the usual one is stretched by less than a tenth */
      private static const DRAWN:Number = 90;

      private var edge:Number = 0;
      private var art:Loader = null;
      private var ready:Boolean = false;
      private var beyond:Shape = null;
      private var beyondA:Number = 0;
      private var beyondB:Number = 0;

      public function HearthlightFrame()
      {
         super();
         addEventListener(Event.ENTER_FRAME, look);
      }

      protected function measure():Number
      {
         return HearthlightWide.edge();
      }

      protected function places():void
      {
         HearthlightWide.scenes(this, edge);
      }

      private function look(e:Event):void
      {
         var w:Number = measure();
         if (w == 0 && edge == 0)
         {
            return;
         }
         edge = w;
         places();
         lay();
      }

      private function lay():void
      {
         var by:Number = Math.min(edge, HearthlightWide.MOST), own:DisplayObject = getChildAt(0), wide:Boolean, c:DisplayObjectContainer;
         if (by > DRAWN && art == null)
         {
            art = new Loader();
            art.contentLoaderInfo.addEventListener(Event.COMPLETE, drawn);
            art.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, missing);
            art.load(new URLRequest("hearthlight_wide_" + currentLabel + ".swf"));
         }
         wide = ready && by > DRAWN;
         if (own.visible == wide)
         {
            own.visible = !wide;
         }
         if (ready && art.visible != wide)
         {
            art.visible = wide;
         }
         if (wide)
         {
            c = art.content as DisplayObjectContainer;
            put(c.getChildAt(0), -by, LEFT, 372);
            put(c.getChildAt(1), LEFT, RIGHT, 1836);
            put(c.getChildAt(2), RIGHT, 1920 + by, 372);
         }
         else
         {
            put(own, -by, 1920 + by, 1920);
         }
         if (edge > by || beyond != null)
         {
            rest(by);
         }
      }

      /* A picture that is wide units wide goes from one place on the stage to another. */
      private function put(o:DisplayObject, a:Number, b:Number, wide:Number):void
      {
         var x:Number = HearthlightWide.local(this, a), s:Number = (HearthlightWide.local(this, b) - x) / wide;
         if (Math.abs(o.x - x) > 0.06)
         {
            o.x = x;
         }
         if (Math.abs(o.scaleX - s) > 0.0004)
         {
            o.scaleX = s;
         }
      }

      /* What is left beside the frame on a 32:9 screen. */
      private function rest(by:Number):void
      {
         var a:Number, b:Number;
         if (beyond == null)
         {
            beyond = new Shape();
         }
         a = HearthlightWide.local(this, -edge);
         b = HearthlightWide.local(this, -by);
         if (a != beyondA || b != beyondB)
         {
            beyondA = a;
            beyondB = b;
            beyond.graphics.clear();
            beyond.graphics.beginFill(0x0A0E11, 0.88);
            beyond.graphics.drawRect(a, 0, b - a, 1080);
            beyond.graphics.drawRect(HearthlightWide.local(this, 1920 + by), 0, b - a, 1080);
            beyond.graphics.endFill();
         }
         if (beyond.parent == null)
         {
            addChild(beyond);
         }
      }

      private function drawn(e:Event):void
      {
         var c:DisplayObjectContainer = art.content as DisplayObjectContainer;
         if (c == null || c.numChildren < 3)
         {
            return;
         }
         ready = true;
         art.mouseEnabled = false;
         art.mouseChildren = false;
         addChild(art);
         lay();
      }

      /* Without the picture the usual one stays, stretched. */
      private function missing(e:IOErrorEvent):void
      {
      }
   }
}
