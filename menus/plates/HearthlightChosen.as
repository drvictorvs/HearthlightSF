package {
   import flash.display.DisplayObject;
   import flash.display.DisplayObjectContainer;
   import flash.display.MovieClip;
   import flash.display.Sprite;
   import flash.events.MouseEvent;
   import flash.geom.ColorTransform;
   import flash.utils.getQualifiedClassName;

   /* The gold piece behind the chosen skill, in the shape of its badge. It lies in the clip that held the badge's outline (SkillHighlight_mc), which the menu shows
      and moves together with the badge. Works with any file of badges, because the picture is in the menu itself. */
   public class HearthlightChosen extends Sprite {
      private static const PICTURE:Array = [HearthlightChosen1, HearthlightChosen2, HearthlightChosen3, HearthlightChosen4, HearthlightChosen5];      // as the game numbers the groups
      private var host:MovieClip;
      private var own:Boolean = false;      // tiles() says when it shows, not the pointer alone
      private var on:Boolean = false;

      /** called once by a badge when it is made */
      public static function dress(patch:Object):void {
         var h:MovieClip = patch["SkillHighlight_mc"] as MovieClip;
         var n:String = getQualifiedClassName(patch).split("_").pop();
         if (h == null || "12345".indexOf(n) < 0) return;
         var p:HearthlightChosen = new HearthlightChosen();
         p.host = h;
         h.stop();
         for (var i:int = 0; i < h.numChildren; i++) h.getChildAt(i).alpha = 0;
         p.name = "HearthlightChosen";
         p.addChild(new (PICTURE[int(n) - 1] as Class)() as DisplayObject);
         h.addChild(p);
         h.transform.colorTransform = new ColorTransform();
         DisplayObjectContainer(patch).addEventListener(MouseEvent.ROLL_OUT, p.after, false, -10);
         if (patch["RollOnOffCatcher_mc"]) patch["RollOnOffCatcher_mc"].addEventListener(MouseEvent.ROLL_OUT, p.after, false, -10);
      }
      private function after(e:MouseEvent):void { if (own) host.visible = on; }

      /** Skill Menu UI Overhaul and Fields of Expertise: the chosen skill, and a darker piece under the pointer. list: the menu's tiles */
      public static function tiles(list:Array, chosen:int, hover:int, size:Number, focus:Boolean):void {
         for (var i:int = 0; i < list.length; i++) {
            list[i].ring.graphics.clear();
            var h:MovieClip = list[i].clip ? list[i].clip["SkillHighlight_mc"] as MovieClip : null;
            var p:HearthlightChosen = h ? h.getChildByName("HearthlightChosen") as HearthlightChosen : null;
            if (p == null) continue;
            var k:Number = i == chosen ? (focus ? 1 : .86) : .62;
            p.own = true;
            p.on = i == chosen || i == hover;
            h.visible = p.on;
            h.transform.colorTransform = new ColorTransform(k, k, k, 1);
         }
      }
   }
}
