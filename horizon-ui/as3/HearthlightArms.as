package
{
   import flash.display.DisplayObject;
   import flash.display.Loader;
   import flash.display.Sprite;
   import flash.events.Event;
   import flash.events.IOErrorEvent;
   import flash.geom.Rectangle;
   import flash.net.URLRequest;
   import flash.system.ApplicationDomain;
   import flash.system.LoaderContext;

   /**
    * The modelled picture of the weapon in hand, for Horizon's equipment card. They are the files that Hearthlight's favorites menu uses, one for each weapon; Horizon's flat symbol
    * stays while the picture is loading, and where there is none.
    */
   public class HearthlightArms
   {
      private static const FOLDER:String = "Hearthlight/Favorites/";
      /** weapon -> 1 asked for, 2 there, 3 there is none */
      private static var state:Object = {};
      private static var loaders:Array = [];
      private static var last:Array = null;
      private static var shown:DisplayObject = null;

      /** host: the sprite that holds the flat symbol. flat: the symbol, or null. box: the place for it */
      public static function over(host:Sprite, flat:DisplayObject, weapon:String, box:Rectangle) : void
      {
         last = [host,flat,weapon,box];
         if(shown != null && shown.parent != null)
         {
            shown.parent.removeChild(shown);
         }
         shown = null;
         if(host == null || flat == null || weapon == null || weapon.length == 0 || HearthlightLook.PLAIN)
         {
            return;
         }
         flat.visible = true;
         if(state[weapon] == undefined)
         {
            ask(weapon);
            return;
         }
         if(state[weapon] != 2)
         {
            return;
         }
         var c:Class = ApplicationDomain.currentDomain.getDefinition("HL_" + weapon) as Class;
         var p:DisplayObject = new c() as DisplayObject;
         var b:Rectangle = p.getBounds(p);
         var k:Number = Math.min(box.width / b.width,box.height / b.height);
         p.scaleX = p.scaleY = k;
         p.x = box.x + (box.width - b.width * k) / 2 - b.x * k;
         p.y = box.y + (box.height - b.height * k) / 2 - b.y * k;
         host.addChild(p);
         flat.visible = false;
         shown = p;
      }

      private static function ask(weapon:String) : void
      {
         state[weapon] = 1;
         var l:Loader = new Loader();
         loaders.push(l);
         var done:Function = function(e:Event):void
         {
            state[weapon] = e.type == Event.COMPLETE && ApplicationDomain.currentDomain.hasDefinition("HL_" + weapon) ? 2 : 3;
            if(last != null && last[2] == weapon)
            {
               over(last[0],last[1],last[2],last[3]);
            }
         };
         l.contentLoaderInfo.addEventListener(Event.COMPLETE,done);
         l.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR,done);
         try
         {
            l.load(new URLRequest(FOLDER + weapon + ".swf"),new LoaderContext(false,ApplicationDomain.currentDomain));
         }
         catch(e:Error)
         {
            state[weapon] = 3;
         }
      }
   }
}
