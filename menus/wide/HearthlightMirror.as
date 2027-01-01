package
{
   import flash.display.MovieClip;
   import flash.events.Event;

   /* In the character creator: a clip that is there all the time and keeps the character's place on a wide screen.
      The page itself goes on beside the stage by its mirrored parts (widecreator.py) and needs no script. */
   public class HearthlightMirror extends MovieClip
   {
      private var edge:Number = 0;

      public function HearthlightMirror()
      {
         super();
         addEventListener(Event.ENTER_FRAME, look);
      }

      private function look(e:Event):void
      {
         var w:Number = HearthlightWide.edge();
         if (w != 0 || edge != 0)
         {
            edge = w;
            HearthlightWide.scenes(this, w);
         }
      }
   }
}
