package {
   import flash.display.DisplayObject;
   import flash.display.MovieClip;
   import flash.events.Event;
   import flash.geom.ColorTransform;

   /* The clip with a category's picture. StarUI Inventory colours a whole row, picture and all, by the rarity of what is equipped.
      This takes the colour off the picture again and leaves the letters and the row as they are. How see-through it is stays the menu's choice. */
   public class HearthlightSort extends MovieClip {
      private static const NEAR:Number = .004;

      public function HearthlightSort() {
         super();
         stop();
         addEventListener(Event.ENTER_FRAME, look);
      }
      private function look(e:Event):void {
         if (!stage) return;
         var r:Number = 1, g:Number = 1, b:Number = 1, ro:Number = 0, go:Number = 0, bo:Number = 0;
         var c:ColorTransform, p:DisplayObject = parent, n:int = 0;
         while (p && n++ < 4) {
            c = p.transform.colorTransform;
            r *= c.redMultiplier;   ro = ro * c.redMultiplier + c.redOffset;
            g *= c.greenMultiplier; go = go * c.greenMultiplier + c.greenOffset;
            b *= c.blueMultiplier;  bo = bo * c.blueMultiplier + c.blueOffset;
            p = p.parent;
         }
         if (r < .02 || g < .02 || b < .02) return;
         r = 1 / r; g = 1 / g; b = 1 / b; ro *= -r; go *= -g; bo *= -b;
         c = transform.colorTransform;
         if (off(c.redMultiplier, r) || off(c.greenMultiplier, g) || off(c.blueMultiplier, b) || off(c.redOffset / 255, ro / 255) || off(c.greenOffset / 255, go / 255) || off(c.blueOffset / 255, bo / 255))
            transform.colorTransform = new ColorTransform(r, g, b, c.alphaMultiplier, ro, go, bo, 0);
      }
      private static function off(a:Number, b:Number):Boolean { return a - b > NEAR || b - a > NEAR; }
   }
}
