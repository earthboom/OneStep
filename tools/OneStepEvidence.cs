using System;
using System.Diagnostics;
using System.IO;
using System.IO.MemoryMappedFiles;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;
using System.Threading;
#if NET && ONESTEP_INSPECT
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;
#endif

// The runner compiles this same source into the inspector, host and each DLL.
internal static class OneStepEvidence
{
#if ONESTEP_INSPECT
    static void Main(string[] paths)
    {
        foreach (string path in paths) {
#if NET
            string name = AssemblyName.GetAssemblyName(path).FullName;
            Guid id;
            using (var reader = new PEReader(File.OpenRead(path))) {
                var metadata = reader.GetMetadataReader();
                id = metadata.GetGuid(metadata.GetModuleDefinition().Mvid);
            }
#else
            Assembly asm = Assembly.ReflectionOnlyLoadFrom(path);
            if (!String.Equals(asm.Location, path, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("Assembly resolved to another image");
            string name = asm.FullName;
            Guid id = asm.ManifestModule.ModuleVersionId;
#endif
            Console.WriteLine(id.ToString("D") + " " +
                Convert.ToBase64String(Encoding.UTF8.GetBytes(name)));
        }
    }
#else
#if ONESTEP_HOST
    [ModuleInitializer]
    internal static void Entry()
    {
        Loaded(typeof(OneStepEvidence).Assembly);
    }
#endif

    internal static void Loaded(Assembly assembly)
    {
        Report(assembly.ManifestModule, "");
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    internal static void Executed()
    {
        MethodBase caller = new StackFrame(1, false).GetMethod();
        if (caller.Module != typeof(OneStepEvidence).Module || caller.IsGenericMethod ||
            caller.DeclaringType == null || caller.DeclaringType.IsGenericType)
            throw new InvalidOperationException("Expected a non-generic method in the instrumented module");
        string[] parameters = Array.ConvertAll(caller.GetParameters(),
            p => p.ParameterType.FullName);
        Report(caller.Module, caller.DeclaringType.FullName + "." + caller.Name +
            "(" + String.Join(",", parameters) + ")");
    }

    // Send only task data. The receiver gets the client PID from the OS.
    internal static bool CommitTask(string id, string type, string input, string result)
    {
        string name = Environment.GetEnvironmentVariable("ONESTEP_RECEIVER");
        if (String.IsNullOrEmpty(name)) throw new InvalidOperationException("Missing receiver");
        string[] fields = { id, type, input, result };
        foreach (string field in fields)
            if (field == null || field.IndexOf('\0') >= 0) throw new InvalidDataException();
        byte[] bytes = new UnicodeEncoding(false, false, true).GetBytes(String.Join("\0", fields));
        if (bytes.Length > 65536) throw new InvalidDataException("Oversized receiver request");
        using (var pipe = new System.IO.Pipes.NamedPipeClientStream(".", name,
                System.IO.Pipes.PipeDirection.InOut)) {
            pipe.Connect(5000);
            pipe.Write(bytes, 0, bytes.Length);
            return pipe.ReadByte() == 1;
        }
    }

    internal static void QueueTask(string exe, string id, string type, string input)
    {
        Work(new string[] { "queue", exe, id, type, input });
    }

    internal static void BeginTask(string id, string type, string input)
    {
        string[] args = Environment.GetCommandLineArgs();
        string[] fields = new string[args.Length + 3];
        fields[0] = "start";
        fields[1] = id;
        fields[2] = type;
        fields[3] = input;
        Array.Copy(args, 1, fields, 4, args.Length - 1);
        Work(fields);
    }

    internal static void FinishTask(string id, string value)
    {
        Work(new string[] { "finish", id, value });
    }

    internal static void Dispatch(string exe, string id)
    {
        Work(new string[] { "dispatch", exe, id });
    }

    internal static void Begin()
    {
        string[] fields = Environment.GetCommandLineArgs();
        fields[0] = "begin";
        Work(fields);
    }

    internal static void Result(string value)
    {
        Work(new string[] { "result", value });
    }

    static void Work(string[] fields)
    {
        foreach (string field in fields) {
            if (field == null || field.IndexOf('\0') >= 0)
                throw new ArgumentException("Expected work text without NUL");
        }
        Send(new UnicodeEncoding(false, false, true).GetBytes(String.Join("\0", fields) + "\0"), true);
    }

    static void Report(Module module, string method)
    {
        Assembly asm = module.Assembly;
        string[] fields = { Process.GetCurrentProcess().Id.ToString(), asm.Location,
            asm.FullName, module.ModuleVersionId.ToString("D"), method };
        Send(Encoding.UTF8.GetBytes(String.Join("\0", fields)), false);
    }

    static void Send(byte[] data, bool work)
    {
        string token = Environment.GetEnvironmentVariable("ONESTEP_TRACE");
        if (String.IsNullOrEmpty(token)) return;
        string prefix = @"Local\OneStep-" + token;
        if (data.Length > 131072 - 12) throw new InvalidDataException("Checkpoint too large");
        using (var gate = new System.Threading.Mutex(false, prefix + "-gate"))
        using (var map = MemoryMappedFile.OpenExisting(prefix))
        using (var view = map.CreateViewAccessor())
        using (var ready = EventWaitHandle.OpenExisting(prefix + "-ready"))
        using (var ack = EventWaitHandle.OpenExisting(prefix + "-ack")) {
            if (!gate.WaitOne(30000)) throw new TimeoutException();
            try {
                if (work) {
                    view.Write(0, -1);
                    view.Write(4, Process.GetCurrentProcess().Id);
                    view.Write(8, data.Length);
                    view.WriteArray(12, data, 0, data.Length);
                } else {
                    view.Write(0, data.Length);
                    view.WriteArray(4, data, 0, data.Length);
                }
                ready.Set();
                if (!ack.WaitOne(30000)) throw new TimeoutException();
            } finally {
                gate.ReleaseMutex();
            }
        }
    }
#endif
}
