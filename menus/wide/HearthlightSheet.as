package
{
   import flash.display.DisplayObject;
   import flash.display.MovieClip;
   import flash.events.Event;
   import flash.geom.Rectangle;

   /* A clip that holds one picture over the whole screen, a tint or a texture without a border. */
   public class HearthlightSheet extends MovieClip
   {
      private var edge:Number = 0;
      private var x0:Number;
      private var s0:Number;

      public function HearthlightSheet()
      {
         super();
         addEventListener(Event.ENTER_FRAME, look);
      }

      private function look(e:Event):void
      {
         var w:Number = HearthlightWide.edge(), o:DisplayObject, r:Rectangle, a:Number, b:Number;
         if (w != 0 || edge != 0)
         {
            HearthlightWide.scenes(this, w);
         }
         if (w == edge)
         {
            return;
         }
         o = getChildAt(0);
         if (edge == 0)
         {
            x0 = o.x;
            s0 = o.scaleX;
         }
         edge = w;
         o.x = x0;
         o.scaleX = s0;
         if (w != 0)
         {
            r = o.getBounds(o);
            a = HearthlightWide.local(this, -w);
            b = HearthlightWide.local(this, 1920 + w);
            o.scaleX = (b - a) / r.width;
            o.x = a - r.x * o.scaleX;
         }
      }
   }
}
