package
{
   import flash.geom.Point;

   /* The page picture behind the pause menu. The menu itself stretches the whole clip to the width of the screen, and the
      movie that holds the picture has no access to the player's extensions. So how wide the screen is follows from the
      stretch, and the pieces are laid out against it. */
   public class HearthlightStretchedFrame extends HearthlightFrame
   {
      public function HearthlightStretchedFrame()
      {
         super();
      }

      override protected function measure():Number
      {
         var w:Number = localToGlobal(new Point(1920, 0)).x - localToGlobal(new Point(0, 0)).x;
         return w > 1924 ? (w - 1920) / 2 : 0;
      }

      override protected function places():void
      {
      }
   }
}
