// HearthlightWide: no black bars beside Hearthlight's menus on screens wider than 16:9.
//
// Every menu of the game has a set of flags. One of them, 0x08000000, stands for "show me in 16:9": the game then
// draws the menu into a 16:9 area and leaves the rest of the screen black. The menus
// get it in their constructors, by an instruction of the form
//
//     or dword ptr [menu + 0C0h], 28000313h
//
// This plugin takes that one bit out of the numbers of the menus below while the game's window is wider than 16:9. The
// menus' own movies then lay themselves out over the width they can see (menus/wide/). The game already draws items,
// planets and the character at the right proportions for a menu without the flag.
//
// Not in the list, because they need their bars: the main menu (its video is 16:9), Creations, the login window, the
// slates, documents and terminals.
//
// The instructions are found by their bytes, so nothing here depends on a version of the game. If there are more or fewer
// of them than expected, that menu stays as it is. License: GPL-3.0 with the modding exceptions, see licences/.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <shlobj.h>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>

// ---- the part of SFSE's plugin interface used here (sfse/PluginAPI.h, MIT, (c) 2023 Ian Patterson)
struct SFSEInterface
{
	std::uint32_t sfseVersion, runtimeVersion, interfaceVersion;
	void* (*QueryInterface)(std::uint32_t id);
	std::uint32_t (*GetPluginHandle)();
	const void* (*GetPluginInfo)(const char* name);
};
struct SFSEMessage
{
	const char*   sender;
	std::uint32_t type, dataLen;
	void*         data;
};
struct SFSEMessaging
{
	std::uint32_t interfaceVersion;
	bool (*RegisterListener)(std::uint32_t listener, const char* sender, void (*handler)(SFSEMessage*));
	bool (*Dispatch)(std::uint32_t sender, std::uint32_t type, void* data, std::uint32_t dataLen, const char* receiver);
};
struct SFSEPluginVersionData
{
	std::uint32_t dataVersion, pluginVersion;
	char          name[256], author[256];
	std::uint32_t addressIndependence, structureIndependence, compatibleVersions[16], seVersionRequired, reservedNonBreaking, reservedBreaking;
};
static_assert(sizeof(SFSEPluginVersionData) == 604);
enum : std::uint32_t { kMessaging = 1, kPostDataLoad = 2 };

extern "C"
{
	__declspec(dllexport) SFSEPluginVersionData SFSEPlugin_Version{ 1, 0x01020000, "HearthlightWide", "drvictorvs", 1 /* signatures */, 1 /* no structures */, {}, 0, 0, 0 };
	__declspec(dllexport) bool                  SFSEPlugin_Load(const SFSEInterface* sfse);
}

namespace
{
	constexpr std::uint32_t kLetterbox = 0x08000000;
	struct Menu
	{
		const char*   name;
		std::uint32_t flags;
		int           count = 1;     // menus that share these flags
		int           hits  = 0;     // instructions found
		std::uint8_t* number[8]{};   // where the flags stand in them
	};
	Menu g_menus[] = {
		{ "InventoryMenu", 0x28000313 },
		{ "ContainerMenu", 0x28001381 },
		{ "BarterMenu", 0x28000383 },
		{ "DataMenu", 0x29000713 },
		{ "StatusMenu", 0x28000393 },
		{ "SkillsMenu", 0x0800058B },
		{ "BSMissionMenu", 0x08000791 },
		{ "ShipCrewMenu", 0x08000313 },
		{ "PauseMenu", 0x08000713 },
		{ "MissionBoardMenu", 0x08000213 },
		{ "ChargenMenu", 0x09000383 },
		{ "WorkshopBuilderMenu", 0x28020201 },
		{ "The five workbenches and ResearchMenu", 0x28000201, 6 },
	};
	int  g_wide = -1;  // what was set last: 1 without bars, 0 as in the game

	void Log(const char* text, ...)
	{
		static FILE* file = [] {
			PWSTR docs = nullptr;
			FILE* f    = nullptr;
			if (SUCCEEDED(SHGetKnownFolderPath(FOLDERID_Documents, 0, nullptr, &docs)))
			{
				wchar_t path[1024];
				if (_snwprintf(path, 1024, L"%ls\\My Games\\Starfield\\SFSE\\Logs\\HearthlightWide.log", docs) > 0)
					f = _wfopen(path, L"w");
			}
			CoTaskMemFree(docs);
			return f;
		}();
		if (!file)
			return;
		va_list a;
		va_start(a, text);
		vfprintf(file, text, a);
		va_end(a);
		fputc('\n', file);
		fflush(file);
	}

	// or dword ptr [reg+0C0h], flags  =  81 88..8F C0 00 00 00 <flags>, reg not rsp/r12. The expected number of them, or none counts.
	void Find()
	{
		auto* base = reinterpret_cast<std::uint8_t*>(GetModuleHandleW(nullptr));
		auto* nt   = reinterpret_cast<IMAGE_NT_HEADERS64*>(base + reinterpret_cast<IMAGE_DOS_HEADER*>(base)->e_lfanew);
		auto* s    = IMAGE_FIRST_SECTION(nt);
		for (int n = 0; n < nt->FileHeader.NumberOfSections; ++n, ++s)
		{
			if (std::strncmp(reinterpret_cast<const char*>(s->Name), ".text", 8) != 0 || s->Misc.VirtualSize < 16)
				continue;
			std::uint8_t *p = base + s->VirtualAddress, *end = p + s->Misc.VirtualSize - 10;
			while (p < end && (p = static_cast<std::uint8_t*>(std::memchr(p, 0x81, end - p))))
			{
				static constexpr std::uint8_t disp[] = { 0xC0, 0, 0, 0 };
				if (p[1] >= 0x88 && p[1] <= 0x8F && p[1] != 0x8C && !std::memcmp(p + 2, disp, 4))
				{
					std::uint32_t v;
					std::memcpy(&v, p + 6, 4);
					for (auto& m : g_menus)
						if (v == m.flags && m.hits++ < 8)
							m.number[m.hits - 1] = p + 6;
				}
				++p;
			}
		}
		for (auto& m : g_menus)
			if (m.hits != m.count)
			{
				Log("%s: %d places found instead of %d. No change there. Another plugin may have been first.", m.name, m.hits, m.count);
				m.count = 0;
			}
	}

	struct Window
	{
		LONG w = 0, h = 0;
	};
	BOOL CALLBACK Biggest(HWND hwnd, LPARAM out)
	{
		DWORD pid = 0;
		RECT  r;
		auto& best = *reinterpret_cast<Window*>(out);
		GetWindowThreadProcessId(hwnd, &pid);
		if (pid == GetCurrentProcessId() && IsWindowVisible(hwnd) && !IsIconic(hwnd) && GetClientRect(hwnd, &r) &&
			static_cast<long long>(r.right) * r.bottom > static_cast<long long>(best.w) * best.h)
			best = { r.right, r.bottom };
		return TRUE;
	}

	void Update()
	{
		Window win;
		EnumWindows(Biggest, reinterpret_cast<LPARAM>(&win));
		if (win.h < 1)
			return;
		// 16:9 and taller screens keep the game's way; a taller one would show a gap above and below instead
		const int wide = win.w * 9.0 > win.h * 16.0 * 1.003;
		if (wide == g_wide)
			return;
		g_wide = wide;
		Log("Window %ld x %ld: %s", win.w, win.h, wide ? "wider than 16:9, no bars" : "as in the game");
		for (auto& m : g_menus)
		{
			const auto want = static_cast<std::uint8_t>((wide ? m.flags & ~kLetterbox : m.flags) >> 24);  // the bit is in the last byte
			for (int i = 0; i < m.count; ++i)
			{
				auto* at = m.number[i] + 3;
				DWORD old;
				if (*at == want || !VirtualProtect(at, 1, PAGE_EXECUTE_READWRITE, &old))
					continue;
				*at = want;
				VirtualProtect(at, 1, old, &old);
				FlushInstructionCache(GetCurrentProcess(), at, 1);
			}
		}
	}

	void Receive(SFSEMessage* msg)
	{
		if (!msg || msg->type < kPostDataLoad)
			return;
		static bool found = false;
		if (!found)
		{
			found = true;
			Find();
		}
		Update();  // again at each save and load, in case the resolution was changed
	}
}

bool SFSEPlugin_Load(const SFSEInterface* sfse)
{
	auto* messages = sfse ? static_cast<SFSEMessaging*>(sfse->QueryInterface(kMessaging)) : nullptr;
	Log("HearthlightWide 1.2.0");
	if (!messages || !messages->RegisterListener(sfse->GetPluginHandle(), "SFSE", Receive))
		Log("SFSE's messages are not available. Nothing is changed.");
	return true;
}
