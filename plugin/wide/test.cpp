// Loads the plugin the way SFSE does, into a program that has the three instructions in its code, and changes the window's shape.
#include <windows.h>
#include <cstdint>
#include <cstdio>
#include <cstring>
struct Interface { std::uint32_t a, b, c; void* (*Query)(std::uint32_t); std::uint32_t (*Handle)(); const void* (*Info)(const char*); };
struct Message { const char* sender; std::uint32_t type, len; void* data; };
struct Messaging { std::uint32_t v; bool (*Register)(std::uint32_t, const char*, void (*)(Message*)); void* dispatch; };
static void (*g_handler)(Message*);
static bool Register(std::uint32_t, const char* s, void (*h)(Message*)) { g_handler = h; return !std::strcmp(s, "SFSE"); }
static Messaging g_messaging{ 1, Register, nullptr };
static void* Query(std::uint32_t id) { return id == 1 ? &g_messaging : nullptr; }
static std::uint32_t Handle() { return 1; }
// the bytes as they stand in Starfield 1.16.244, two instructions that must not be touched, and one flag number without its instruction
__asm__(".text\n.globl code\ncode:\n"
        ".byte 0x41,0x81,0x8f,0xc0,0,0,0,0x13,0x03,0,0x28\n.byte 0x81,0x8b,0xc0,0,0,0,0x81,0x13,0,0x28\n.byte 0x81,0x8e,0xc0,0,0,0,0x83,0x03,0,0x28\n"
        ".byte 0x81,0x8f,0xc0,0,0,0,0x83,0x05,0,0x28\n.byte 0x81,0x8f,0xc4,0,0,0,0x13,0x03,0,0x28\n.byte 0x13,0x03,0,0x28\n");
extern "C" std::uint8_t code[];
static bool Is(int last)
{
	static const std::uint8_t keep[] = { 0x41,0x81,0x8f,0xc0,0,0,0,0x13,0x03,0,0, 0x81,0x8b,0xc0,0,0,0,0x81,0x13,0,0, 0x81,0x8e,0xc0,0,0,0,0x83,0x03,0,0,
		0x81,0x8f,0xc0,0,0,0,0x83,0x05,0,0x28, 0x81,0x8f,0xc4,0,0,0,0x13,0x03,0,0x28, 0x13,0x03,0,0x28 };
	std::uint8_t want[sizeof keep];
	std::memcpy(want, keep, sizeof keep);
	want[10] = want[20] = want[30] = static_cast<std::uint8_t>(last);
	return !std::memcmp(code, want, sizeof want);
}
int main(int, char** argv)
{
	int bad = 0;
	auto check = [&](const char* what, bool ok) { std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what); bad += !ok; };
	HMODULE dll = LoadLibraryA(argv[1]);
	check("loads", dll);
	if (!dll) return 1;
	auto* version = reinterpret_cast<std::uint32_t*>(GetProcAddress(dll, "SFSEPlugin_Version"));
	check("version data", version && version[0] == 1 && !std::strcmp(reinterpret_cast<char*>(version + 2), "HearthlightWide") && version[130] == 1 && version[131] == 1);
	auto load = reinterpret_cast<bool (*)(const Interface*)>(reinterpret_cast<void*>(GetProcAddress(dll, "SFSEPlugin_Load")));
	Interface sfse{ 0, 0, 1, Query, Handle, nullptr };
	check("starts", load && load(&sfse) && g_handler);
	if (!g_handler) return 1;
	HWND w = CreateWindowExA(0, "STATIC", "game", WS_POPUP | WS_VISIBLE, 0, 0, 860, 360, nullptr, nullptr, nullptr, nullptr);
	auto shape = [&](int x, int y) { SetWindowPos(w, nullptr, 0, 0, x, y, SWP_NOZORDER); };
	auto send  = [&](std::uint32_t type) { Message m{ "SFSE", type, 0, nullptr }; g_handler(&m); };
	send(0); check("nothing before the game's data is there", Is(0x28));
	send(2); check("21:9: the three flags are gone, nothing else changed", Is(0x20));
	shape(640, 360); send(6); check("16:9: as in the game", Is(0x28));
	shape(640, 400); send(6); check("16:10: as in the game", Is(0x28));
	shape(640, 352); send(6); check("a little wider than 16:9", Is(0x20));
	shape(1280, 360); send(6); check("32:9", Is(0x20));
	send(6); check("twice the same", Is(0x20));
	return bad;
}
