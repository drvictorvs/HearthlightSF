package
{
   import flash.display.Sprite;
   /** stands in for the plugin of Fields of Expertise: made-up levels, prestiges and bonuses */
   public class HearthlightBench extends Sprite
   {
      public static function points(a:Number = 0, b:Number = 0, ...rest) : *
      {
         var c:int = int(a);
         if(c >= 1 && c <= 6) return b + 3;
         if(c >= 11 && c <= 16) return [62,34,88,15,71,50][c - 11];
         if(c >= 21 && c <= 26) return [2400,60,300,150,610,1300][c - 21];
         if(c == 30) return 200;
         if(c == 31) return 1;
         if(c >= 41 && c <= 46) return [47,8,123,36,265,5][c - 41];
         if(c >= 1000 && c < 2000) return [250,125,80,60,45,30,25,20,15,10,5,5][c % 100 % 12];
         if(c >= 2000 && c < 3000) return 0;
         if(c >= 3000 && c < 4000) return [120,64,40,30,25,20,0,0,0,0,0,0][c % 100 % 12];
         if(c >= 4000 && c < 5000) return [[0,61,30,12,3],[0,1,0,0,0],[0,14,6,2,0],[0,3,2,1,0],[0,31,9,4,1],[0,2,0,0,0]][int((c - 4000) / 100) - 1][c % 100];
         if(c >= 5000 && c < 6000) return 12;
         if(c >= 6000 && c < 7000) return (c - 6000) * 5;
         if(c == 7000 || c == 7001 || c == 7002) return 0;
         if(c >= 8100 && c < 8300) return 0;
         if(c > 90000) return c % 100 > 14 ? 0 : (c * 7 % 38 + 1) * 8192 + c * 13 % 400 + 5;
         return 0;
      }
   }
}
