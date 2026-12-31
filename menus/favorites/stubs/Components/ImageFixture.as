package Components
{
   import flash.display.Bitmap;
   import flash.display.MovieClip;

   /* What HearthlightIcon needs to know of the menu's own class. Compiled against, never put into the menu. */
   public class ImageFixture extends MovieClip
   {
      public function get imageInstance():Bitmap { return null; }
      public function get symbolInstance():MovieClip { return null; }
      public function set onLoadAttemptComplete(f:Function):void {}
      public function LoadSymbol(n:String, directory:String = ""):void {}
      public function Unload():void {}
   }
}
