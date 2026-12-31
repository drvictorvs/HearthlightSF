package
{
   import flash.display.MovieClip;
   import flash.events.Event;

   /* One quarter of a menu's shade, mirrored four times around the middle of the screen: it grows with the screen. */
   public class HearthlightShade extends MovieClip
   {
      private var own:Number;
      private var edge:Number = 0;

      public function HearthlightShade()
      {
         super();
         own = scaleX;
         addEventListener(Event.ENTER_FRAME, look);
      }

      private function look(e:Event):void
      {
         var w:Number = HearthlightWide.edge();
         if (w != edge)
         {
            if (edge == 0)
            {
               own = scaleX;
            }
            edge = w;
            scaleX = own * (1920 + 2 * w) / 1920;
         }
      }
   }
}
