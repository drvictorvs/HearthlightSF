package
{
   import flash.display.Sprite;

   /**
    * Hearthlight's rows for Enhanced Dialogue Interface. That mod draws the ground behind a line as a flat, rounded box in the colour its settings name. After it has drawn one,
    * it calls row(). If the colour is one of Hearthlight's own, the flat box goes and a painted plate of the same size takes its place. With any other colour the mod's drawing stays.
    */
   public class HearthlightDialogue extends Sprite
   {
      /** the colours in Hearthlight's settings file, and the plate that each one stands for */
      private static const COLOUR:Array = ["#D9A55C","#6E3A2C"];
      private static const PLATE:Array = [HearthlightLine,HearthlightRefused];

      /** how far a plate goes beyond the mod's box, so that its rim stays clear of the letters */
      private static const MORE_X:Number = 8;
      private static const MORE_Y:Number = 2;

      public function HearthlightDialogue()
      {
         super();
      }

      public static function row(host:Sprite, box:Object, colour:String, opacity:Number) : void
      {
         while(host.numChildren > 0)
         {
            host.removeChildAt(0);
         }
         var i:int = colour == null ? -1 : COLOUR.indexOf(colour.toUpperCase());
         if(i < 0)
         {
            return;
         }
         host.graphics.clear();
         if(!(opacity > 0) || !(box.width > 0) || !(box.height > 0))
         {
            return;
         }
         var p:HearthlightPiece = new PLATE[i]() as HearthlightPiece;
         p.fit(box.x - MORE_X,box.y - MORE_Y,Math.max(40,box.width + 2 * MORE_X),Math.max(28,box.height + 2 * MORE_Y));
         p.alpha = Math.min(1,opacity / 100);
         host.addChild(p);
      }
   }
}
