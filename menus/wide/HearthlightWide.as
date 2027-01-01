package
{
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.geom.Point;
   import flash.geom.Rectangle;
   import scaleform.gfx.Extensions;

   /* What the classes for wide screens share: how much more than 16:9 can be seen, and the places of the 3D pictures.

      The stage is always 1920 x 1080 units in the middle of the screen. A wider screen shows places left of 0 and right
      of 1920. */
   public class HearthlightWide
   {
      /* The frame goes at most this far beyond the stage, a little more than 24:10, as in HearthlightPage. */
      public static const MOST:Number = 440;

      /* The parts of the screen the game draws an item, a planet or a weapon into. It takes 0 to 1920 for the whole
         width of the screen, however wide that is, so on a wide screen a smaller part has to be told in that measure. */
      private static const SCENES:Array = [["ModelPreview_mc","ModelBounds_mc"],["PlanetPreview_mc","PlanetTextureHolder_mc"],["InventoryWeaponPreview_mc","InventoryTextureHolder_mc"],["InventoryPreviewClipMask_mc"],["ChargenPaperdollSceneRect_mc"]];

      private static var keeper:DisplayObject = null;
      private static var held:Array = null;

      /* Units that can be seen beyond the stage on each side; 0 on 16:9 or between the game's black bars. */
      public static function edge():Number
      {
         var r:Rectangle = Extensions.visibleRect;
         if (r != null && r.height > 1078 && r.height < 1082 && r.width > 1924)
         {
            return (r.width - 1920) / 2;
         }
         return 0;
      }

      /* A place on the stage in the measure of a clip. */
      public static function local(o:DisplayObject, x:Number):Number
      {
         return o.globalToLocal(new Point(x, 0)).x;
      }

      /* Called in every frame; the first clip that asks does it for the whole menu. */
      public static function scenes(from:DisplayObject, edge:Number):void
      {
         var top:DisplayObject = from, o:DisplayObject, path:Array, n:String, i:int, h:Object, p0:Number, ps:Number, g:Number, k:Number, x:Number, s:Number;
         if (from.stage == null || (keeper != null && keeper != from && keeper.stage != null))
         {
            return;
         }
         if (keeper != from)
         {
            keeper = from;
            held = [];
         }
         while (top.parent != null && top.name != "Menu_mc")
         {
            top = top.parent;
         }
         if (top.name != "Menu_mc")
         {
            return;
         }
         k = 1920 / (1920 + 2 * edge);
         for (i = 0; i < SCENES.length; i++)
         {
            path = SCENES[i];
            o = top;
            for each (n in path)
            {
               o = o is DisplayObjectContainer ? DisplayObjectContainer(o).getChildByName(n) : null;
            }
            if (o == null)
            {
               continue;
            }
            h = held[i];
            if (h == null || h.o != o)
            {
               held[i] = h = {"o":o, "x":o.x, "s":o.scaleX, "lx":o.x, "ls":o.scaleX};
            }
            if (Math.abs(o.x - h.lx) > 0.06)
            {
               h.x = o.x;          /* the menu has put it somewhere else: that is its new place */
            }
            if (Math.abs(o.scaleX - h.ls) > 0.002)
            {
               h.s = o.scaleX;
            }
            p0 = o.parent.localToGlobal(new Point(0, 0)).x;
            ps = (o.parent.localToGlobal(new Point(100, 0)).x - p0) / 100;
            if (ps == 0)
            {
               continue;
            }
            g = p0 + ps * h.x;
            x = edge == 0 ? h.x : ((g + edge) * k - p0) / ps;
            s = edge == 0 ? h.s : h.s * k;
            if (Math.abs(o.x - x) > 0.06)
            {
               o.x = x;
            }
            if (Math.abs(o.scaleX - s) > 0.002)
            {
               o.scaleX = s;
            }
            h.lx = o.x;
            h.ls = o.scaleX;
         }
      }
   }
}
