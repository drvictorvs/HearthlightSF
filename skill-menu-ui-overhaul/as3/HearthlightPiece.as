package
{
   import flash.display.DisplayObject;
   import flash.display.Sprite;

   /** A painted piece: child 0 is the whole picture at its own size, children 1 to 9 are the same picture cut in nine, for every other size. */
   public class HearthlightPiece extends Sprite
   {
      private var w0:Number;
      private var h0:Number;
      private var cx:Number;
      private var cy:Number;

      public function HearthlightPiece(w:Number = 1, h:Number = 1, cornerX:Number = 0, cornerY:Number = 0)
      {
         super();
         w0 = w;
         h0 = h;
         cx = cornerX;
         cy = cornerY;
         mouseEnabled = false;
         mouseChildren = false;
      }

      public function fit(px:Number, py:Number, w:Number, h:Number) : void
      {
         var part:DisplayObject = null;
         var i:int = 0;
         var whole:Boolean = numChildren < 10 || Math.abs(w - w0) <= 2 && Math.abs(h - h0) <= 2;
         x = px;
         y = py;
         while(i < numChildren)
         {
            getChildAt(i).visible = i == 0 == whole;
            i++;
         }
         if(whole)
         {
            part = getChildAt(0);
            part.scaleX = w / w0;
            part.scaleY = h / h0;
            return;
         }
         var sx:Number = Math.max(0.01,(w - 2 * cx) / (w0 - 2 * cx));
         var sy:Number = Math.max(0.01,(h - 2 * cy) / (h0 - 2 * cy));
         i = 0;
         while(i < 9)
         {
            part = getChildAt(i + 1);
            part.scaleX = i % 3 == 1 ? sx : 1;
            part.scaleY = int(i / 3) == 1 ? sy : 1;
            part.x = i % 3 == 0 ? 0 : (i % 3 == 1 ? cx - cx * sx : w - w0);
            part.y = i < 3 ? 0 : (i < 6 ? cy - cy * sy : h - h0);
            i++;
         }
      }
   }
}
