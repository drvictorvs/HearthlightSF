package {
   import flash.display.MovieClip;
   import flash.events.Event;

   /* A panel whose height the menu's script sets to fit the text. Its timeline has one frame for every STEP units of height,
      cut to length with the lower rim set on, so nothing is pressed flat. What is left (under one unit) is scaled. */
   public class HearthlightPanel extends MovieClip {
      private static const LOW:Number = 40;
      private static const STEP:Number = 2;
      private var part:Number = 0;

      public function HearthlightPanel() {
         super();
         stop();
         addEventListener(Event.ENTER_FRAME, look);
         fit(75);
      }
      override public function set height(v:Number):void { fit(v); }

      private function fit(v:Number):void {
         if (!(v > 0)) return;
         var f:int = Math.max(0, Math.min(totalFrames - 1, Math.round((v - LOW) / STEP)));
         if (currentFrame != f + 1) gotoAndStop(f + 1);
         part = v / (LOW + STEP * f);
         scaleY = part;
      }
      /* in case the height was changed by another way */
      private function look(e:Event):void {
         if (Math.abs(scaleY - part) > .001) fit(scaleY * (LOW + STEP * (currentFrame - 1)));
      }
   }
}
