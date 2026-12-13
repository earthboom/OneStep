#pragma once
// Cooperative evidence for trusted MSVC code. Never call from DllMain or a loader callback.
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <wchar.h>

#ifdef __cplusplus
extern "C" IMAGE_DOS_HEADER __ImageBase;
#else
extern IMAGE_DOS_HEADER __ImageBase;
#endif

#pragma pack(push, 1)
typedef struct {
    DWORD pid;
    uint64_t module;
    char function[128];
} OneStepObservation;
#pragma pack(pop)

static void onestep_send(const void *data, size_t size) {
    wchar_t token[48], name[80];
    DWORD len = GetEnvironmentVariableW(L"ONESTEP_TRACE", token, 48);
    if (!len || len >= 48) return;
    swprintf_s(name, 80, L"Local\\OneStep-%ls", token);
    HANDLE mapping = OpenFileMappingW(FILE_MAP_WRITE, FALSE, name);
    if (!mapping) return;
    void *msg = MapViewOfFile(mapping, FILE_MAP_WRITE, 0, 0, size);
    swprintf_s(name, 80, L"Local\\OneStep-%ls-lock", token);
    HANDLE lock = CreateMutexW(NULL, FALSE, name);
    swprintf_s(name, 80, L"Local\\OneStep-%ls-ready", token);
    HANDLE ready = OpenEventW(EVENT_MODIFY_STATE, FALSE, name);
    swprintf_s(name, 80, L"Local\\OneStep-%ls-ack", token);
    HANDLE ack = OpenEventW(SYNCHRONIZE, FALSE, name);
    if (msg && lock && ready && ack && WaitForSingleObject(lock, 30000) == WAIT_OBJECT_0) {
        memcpy(msg, data, size);
        // Keep this module live until the runner resolves its path in this process.
        if (SetEvent(ready)) WaitForSingleObject(ack, 30000);
        ReleaseMutex(lock);
    }
    if (ack) CloseHandle(ack);
    if (ready) CloseHandle(ready);
    if (lock) CloseHandle(lock);
    if (msg) UnmapViewOfFile(msg);
    CloseHandle(mapping);
}

static void onestep_observe(HMODULE module, const char *function) {
    OneStepObservation msg = {0};
    if (!module || strlen(function) >= 128) return;
    msg.pid = GetCurrentProcessId();
    msg.module = (uint64_t)(uintptr_t)module;
    strcpy_s(msg.function, 128, function);
    onestep_send(&msg, sizeof(msg));
}

// Match the managed probe's UTF-16 work records. Use wmain for work events
// so the probe reads the CRT's actual argument vector, including empty arguments.
static void onestep_fields(const wchar_t *const *fields, int count, int with_args) {
    const size_t limit = 131072;
    DWORD *message = (DWORD *)malloc(limit);
    size_t offset = 3 * sizeof(DWORD);
    if (!message || (with_args && (!__wargv || __argc < 1))) abort();
    int total = count + (with_args ? __argc - 1 : 0);
    for (int i = 0; i < total; ++i) {
        const wchar_t *field = i < count ? fields[i] : __wargv[i - count + 1];
        if (!field) abort();
        size_t bytes = (wcslen(field) + 1) * sizeof(wchar_t);
        if (bytes > limit - offset) abort();
        memcpy((BYTE *)message + offset, field, bytes);
        offset += bytes;
    }
    message[0] = 0xffffffff;
    message[1] = GetCurrentProcessId();
    message[2] = (DWORD)(offset - 3 * sizeof(DWORD));
    onestep_send(message, offset);
    free(message);
}

static void onestep_work(const wchar_t *kind, const wchar_t *value, const wchar_t *id) {
    const wchar_t *fields[] = {kind, value, id};
    onestep_fields(fields, id ? 3 : (value ? 2 : 1), !value);
}

static void onestep_queue_task(const wchar_t *exe, const wchar_t *id, const wchar_t *type, const wchar_t *input) {
    const wchar_t *fields[] = {L"queue", exe, id, type, input};
    onestep_fields(fields, 5, 0);
}

static void onestep_begin_task(const wchar_t *id, const wchar_t *type, const wchar_t *input) {
    const wchar_t *fields[] = {L"start", id, type, input};
    onestep_fields(fields, 4, 1);
}

static int onestep_commit_task(const wchar_t *id, const wchar_t *type,
                               const wchar_t *input, const wchar_t *result) {
    wchar_t pipe[96], name[64], message[32768];
    const wchar_t *fields[] = { id, type, input, result };
    size_t used = 0;
    DWORD len = GetEnvironmentVariableW(L"ONESTEP_RECEIVER", name, 64), read = 0;
    BYTE ack = 0;
    if (!len || len >= 64) return 0;
    swprintf_s(pipe, 96, L"\\\\.\\pipe\\%ls", name);
    for (int i = 0; i < 4; i++) {
        if (!fields[i]) return 0;
        size_t count = wcslen(fields[i]) + (i < 3);
        if (count > 32768 - used) return 0;
        memcpy(message + used, fields[i], count * sizeof(wchar_t));
        used += count;
    }
    return CallNamedPipeW(pipe, message, (DWORD)(used * sizeof(wchar_t)),
                          &ack, 1, &read, 5000) && read == 1 && ack == 1;
}

#define ONESTEP_COMMIT_TASK(id, type, input, result) onestep_commit_task((id), (type), (input), (result))
#define ONESTEP_QUEUE_TASK(exe, id, type, input) onestep_queue_task((exe), (id), (type), (input))
#define ONESTEP_BEGIN_TASK(id, type, input) onestep_begin_task((id), (type), (input))
#define ONESTEP_FINISH_TASK(id, value) onestep_work(L"finish", (id), (value))
#define ONESTEP_DISPATCH(exe, id) onestep_work(L"dispatch", (exe), (id))
#define ONESTEP_BEGIN() onestep_work(L"begin", NULL, NULL)
#define ONESTEP_RESULT(value) onestep_work(L"result", (value), NULL)
#define ONESTEP_LOADED(handle) onestep_observe((handle), "")
#define ONESTEP_EXECUTED() onestep_observe((HMODULE)&__ImageBase, __func__)
