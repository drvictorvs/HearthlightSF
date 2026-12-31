package
{
   import flash.display.DisplayObject;
   import flash.display.MovieClip;
   import flash.events.Event;
   import flash.geom.ColorTransform;

   /* The class of the clip that shows a slot's icon, in place of the menu's own ItemIcon.

      The menu painted every icon in one colour. Icons that Hearthlight has a rendered picture of are shown as they are:
      the kinds of item in the menu itself (KINDS), and weapons, powers and the icons of StarUI Injector (Pictures.LIST),
      each of which is a small file in Hearthlight/Favorites. Every other icon is loaded from where it was asked for and
      keeps the one colour, and so does an icon whose picture isn't there. */
   public class HearthlightIcon extends ItemIcon
   {
      private static const FOLDER:String = "Hearthlight/Favorites/";
      private static const KINDS:Object = {Apparel: 1, Drink: 1, Food: 1, Grenade: 1, Helmet: 1, Meds: 1, Mine: 1, Pack: 1, Spacesuit: 1, Weapon_Generic: 1};
      private static var pictures:Object = null;      /* class asked for -> the picture's name */
      private static var missing:Object = {};         /* pictures that didn't load */

      private var told:Function = null;               /* the menu's own listener */
      private var askedName:String = "";
      private var askedDirectory:String = "";
      private var picture:String = "";                /* the picture asked for in its place */
      private var rendered:Boolean = false;
      private var again:Boolean = false;
      private var painted:DisplayObject = null;
      private var dark:Boolean = false;

      public function HearthlightIcon()
      {
         super();
         if (pictures == null)
         {
            pictures = {};
            for each (var n:String in Pictures.LIST.split(" "))
            {
               pictures[n] = n;
            }
         }
         super.onLoadAttemptComplete = loaded;
         addEventListener(Event.ENTER_FRAME, look);
      }

      override public function set onLoadAttemptComplete(f:Function):void
      {
         told = f;
      }

      override public function LoadSymbol(n:String, directory:String = ""):void
      {
         var short:String = n.substr(n.lastIndexOf(".") + 1);
         askedName = n;
         askedDirectory = directory;
         again = false;
         painted = null;
         picture = pictures.hasOwnProperty(short) && !missing.hasOwnProperty(short) ? short : "";
         rendered = picture != "" || KINDS.hasOwnProperty(n);
         if (picture != "")
         {
            super.LoadSymbol("HL_" + picture, FOLDER + picture);
         }
         else
         {
            super.LoadSymbol(n, directory);
         }
      }

      override public function Unload():void
      {
         again = false;
         painted = null;
         super.Unload();
      }

      private function loaded():void
      {
         if (picture != "" && symbolInstance == null)
         {
            missing[picture] = 1;
            again = true;               /* not from here: the loader is still busy with the failure */
            return;
         }
         paint();
         if (told != null)
         {
            told();
         }
      }

      private function look(e:Event):void
      {
         if (again)
         {
            LoadSymbol(askedName, askedDirectory);
         }
         paint();
      }

      private function paint():void
      {
         var icon:DisplayObject = symbolInstance != null ? symbolInstance : imageInstance;
         var slot:MovieClip = parent as MovieClip;
         var selected:Boolean = slot != null && slot.currentLabel == "Selected";
         if (icon == null || (icon == painted && selected == dark))
         {
            return;
         }
         painted = icon;
         dark = selected;
         if (icon != symbolInstance || !rendered)
         {
            icon.transform.colorTransform = selected ? new ColorTransform(0, 0, 0, 1, 66, 53, 41, 0) : new ColorTransform(0, 0, 0, 1, 231, 207, 169, 0);
         }
      }
   }
}
