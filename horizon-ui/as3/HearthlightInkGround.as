package
{
   import flash.display.Sprite;

   /** the painted pieces under a card of Horizon UI; the pen that lays them is found through it */
   public class HearthlightInkGround extends Sprite
   {
      public var pen:Object;

      public function HearthlightInkGround(p:Object)
      {
         super();
         pen = p;
      }
   }
}
