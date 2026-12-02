// Single-file launcher. Unpacks the embedded application once per version into
// %LOCALAPPDATA%\AsistentPPL\program\<version> and starts it. Compiled with the csc.exe that ships with Windows.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Asistent Aeroclubul României")]
[assembly: AssemblyProduct("Asistent Aeroclubul României")]
[assembly: AssemblyVersion("1.0.0.0")]

static class Launcher
{
    const string Exe = "AsistentPPL.exe";

    const string Title = "Asistent Aeroclubul României";

    [STAThread]
    static int Main(string[] argv)
    {
        Application.EnableVisualStyles();
        // --paza <pid>: the hidden watchdog; --jurnal: only write the diagnostic report. Neither goes to the program.
        var args = new System.Collections.Generic.List<string>();
        int guard = 0; bool report = false;
        for (int i = 0; i < argv.Length; i++)
        {
            if (argv[i] == "--paza" && i + 1 < argv.Length) int.TryParse(argv[++i], out guard);
            else if (argv[i] == "--jurnal") report = true;
            else args.Add(argv[i]);
        }
        if (guard > 0) return Watch(guard);
        if (report) { SaveReport("--jurnal", null); return 0; }

        Assembly me = Assembly.GetExecutingAssembly();
        string version;
        using (var r = new StreamReader(me.GetManifestResourceStream("version"))) version = r.ReadToEnd().Trim();
        string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "AsistentPPL", "program");
        string target = Path.Combine(root, version);
        string mark = Path.Combine(target, "complet.txt");
        try
        {
            bool first;
            using (var mutex = new Mutex(false, "Local\\AsistentPPL-instalare"))
            {
                try { mutex.WaitOne(); } catch (AbandonedMutexException) { }
                try
                {
                    first = !File.Exists(mark);
                    if (first && !Unpack(me, target, mark)) return 1;
                }
                finally { mutex.ReleaseMutex(); }
            }
            var psi = new ProcessStartInfo(Path.Combine(target, Exe)) { UseShellExecute = false, WorkingDirectory = target };
            psi.Arguments = string.Join(" ", args.ConvertAll(a => "\"" + a.Replace("\"", "") + "\"").ToArray());
            Process started = Process.Start(psi);
            try
            {   // a hidden copy of this file waits for the program and offers the report if it ends badly
                Process.Start(new ProcessStartInfo(Application.ExecutablePath, "--paza " + started.Id)
                    { UseShellExecute = false, CreateNoWindow = true, WindowStyle = ProcessWindowStyle.Hidden });
            }
            catch (Exception e) { Note("paza nu a pornit: " + e.Message); }
            if (first) RemoveOld(root, target);
            return 0;
        }
        catch (Exception e)
        {
            Note("pornire esuata: " + e);
            string text = "Aplicația nu a putut porni.\n\n" + e.Message + "\n\nDacă antivirusul sau o regulă a companiei a blocat-o, " +
                "cereți departamentului IT să permită folderul:\n" + root;
            if (NoDialog()) SaveReport("pornire esuata", null);
            else if (MessageBox.Show(text + "\n\nSalvați raportul de diagnostic pe Desktop?", Title, MessageBoxButtons.YesNo, MessageBoxIcon.Error) == DialogResult.Yes)
                SaveReport("pornire esuata", null);
            return 1;
        }
    }

    static bool NoDialog() { return !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("ASISTENT_FARA_DIALOG")); }

    static string JournalFolder()
    {
        string data = Environment.GetEnvironmentVariable("ASISTENT_DATE");
        if (string.IsNullOrEmpty(data)) data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "AsistentPPL");
        return Path.Combine(data, "jurnal");
    }

    [System.Runtime.InteropServices.DllImport("kernel32.dll", SetLastError = true)]
    static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
    [System.Runtime.InteropServices.DllImport("kernel32.dll")]
    static extern uint WaitForSingleObject(IntPtr h, uint ms);
    [System.Runtime.InteropServices.DllImport("kernel32.dll")]
    static extern bool GetExitCodeProcess(IntPtr h, out uint code);
    [System.Runtime.InteropServices.DllImport("kernel32.dll")]
    static extern bool CloseHandle(IntPtr h);

    // Waits for the program; an exit code other than 0 means it did not close normally.
    // (Process.ExitCode refuses a process this one did not start, hence the Win32 calls.)
    static int Watch(int pid)
    {
        int code;
        IntPtr h = OpenProcess(0x00100000 | 0x1000, false, pid);       // SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
        if (h == IntPtr.Zero) { Note("paza: nu pot deschide procesul " + pid + " (eroarea " + System.Runtime.InteropServices.Marshal.GetLastWin32Error() + ")"); return 0; }
        try
        {
            uint c;
            WaitForSingleObject(h, 0xFFFFFFFF);
            if (!GetExitCodeProcess(h, out c)) { Note("paza: nu pot citi codul de iesire"); return 0; }
            code = unchecked((int)c);
        }
        finally { CloseHandle(h); }
        if (code == 0) return 0;
        Note("programul s-a oprit cu codul " + code);
        if (NoDialog()) SaveReport("cadere", code);
        else if (MessageBox.Show("Aplicația s-a închis neașteptat. Conversațiile dvs. sunt păstrate.\n\nSalvați raportul de diagnostic pe Desktop?",
                                 Title, MessageBoxButtons.YesNo, MessageBoxIcon.Warning) == DialogResult.Yes)
            SaveReport("cadere", code);
        return 0;
    }

    // One line appended to <data>\jurnal\lansator.txt.
    static void Note(string text)
    {
        try
        {
            string dir = JournalFolder();
            Directory.CreateDirectory(dir);
            File.AppendAllText(Path.Combine(dir, "lansator.txt"),
                DateTime.Now.ToString("yyyy-MM-ddTHH:mm:ss") + " " + text.Replace("\r", " ").Replace("\n", " ") + "\r\n", new UTF8Encoding(false));
        }
        catch (Exception) { }
    }

    static string Json(string s)
    {
        var b = new StringBuilder("\"");
        foreach (char c in s)
        {
            if (c == '"') b.Append("\\\"");
            else if (c == '\\') b.Append("\\\\");
            else if (c == '\n') b.Append("\\n");
            else if (c == '\r') b.Append("\\r");
            else if (c == '\t') b.Append("\\t");
            else if (c < 0x20) b.Append("\\u" + ((int)c).ToString("x4"));
            else b.Append(c);
        }
        return b.Append('"').ToString();
    }

    // The last bytes of a file that may be in use, from a line start.
    static string ReadTail(string path, int bytes)
    {
        using (var f = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
        {
            long start = Math.Max(0, f.Length - bytes);
            f.Seek(start, SeekOrigin.Begin);
            var buf = new byte[f.Length - start];
            int got = 0, n;
            while (got < buf.Length && (n = f.Read(buf, got, buf.Length - got)) > 0) got += n;
            string text = new UTF8Encoding(false).GetString(buf, 0, got);
            if (start > 0) { int nl = text.IndexOf('\n'); text = nl < 0 ? "" : text.Substring(nl + 1); }
            return text;
        }
    }

    // Writes Asistent-jurnal-<time>.txt (in ASISTENT_EXPORT, else the Desktop, else the journal folder) and shows it in Explorer.
    static void SaveReport(string reason, int? code)
    {
        try
        {
            string dir = JournalFolder();
            var b = new StringBuilder();
            b.Append("# Asistent Aeroclubul României: raport de diagnostic. Trimiteți acest fișier celui care v-a dat aplicația.\n");
            b.Append("# For the developer or a coding agent: JSON lines written by the launcher. \"lansator\" = why and the exit code of the program,\n");
            b.Append("# \"fisier\" = a file of the journal folder, then the lines of jurnal.jsonl, oldest first. Explained in docs/backend/journal.md.\n");
            b.Append("{\"ev\":\"lansator\",\"t\":" + Json(DateTime.Now.ToString("yyyy-MM-ddTHH:mm:ss")) + ",\"motiv\":" + Json(reason) +
                     ",\"cod\":" + (code.HasValue ? code.Value.ToString() : "null") + "}\n");
            foreach (string name in new[] { "cadere-python.txt", "cadere-python.vechi.txt", "lansator.txt" })
            {
                try
                {
                    string path = Path.Combine(dir, name);
                    if (!File.Exists(path)) continue;
                    string text = ReadTail(path, 60000).Replace("\r\n", "\n").Trim();
                    if (text.Length > 0) b.Append("{\"ev\":\"fisier\",\"nume\":" + Json(name) + ",\"text\":" + Json(text) + "}\n");
                }
                catch (Exception) { }
            }
            try
            {
                string log = Path.Combine(dir, "jurnal.jsonl");
                if (File.Exists(log))
                {
                    string t = ReadTail(log, 400 * 1024);
                    b.Append(t);
                    if (t.Length > 0 && !t.EndsWith("\n")) b.Append('\n');
                }
            }
            catch (Exception) { }
            string outDir = Environment.GetEnvironmentVariable("ASISTENT_EXPORT");
            if (string.IsNullOrEmpty(outDir))
            {
                outDir = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
                if (string.IsNullOrEmpty(outDir) || !Directory.Exists(outDir)) outDir = dir;
            }
            Directory.CreateDirectory(outDir);
            string file = Path.Combine(outDir, "Asistent-jurnal-" + DateTime.Now.ToString("yyyyMMdd-HHmmss") + ".txt");
            File.WriteAllText(file, b.ToString(), new UTF8Encoding(false));
            if (!NoDialog()) Process.Start("explorer.exe", "/select,\"" + file + "\"");
        }
        catch (Exception e)
        {
            if (!NoDialog()) MessageBox.Show("Raportul nu a putut fi salvat.\n\n" + e.Message, Title, MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    static bool Unpack(Assembly me, string target, string mark)
    {
        var form = new Form
        {
            Text = "Asistent Aeroclubul României", ClientSize = new Size(400, 110), FormBorderStyle = FormBorderStyle.FixedDialog, ControlBox = false,
            StartPosition = FormStartPosition.CenterScreen, Font = new Font("Segoe UI", 10), BackColor = Color.White
        };
        form.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        form.Controls.Add(new Label { Text = "Se pregătește aplicația. Durează puțin, doar prima dată.", AutoSize = true, Location = new Point(20, 22) });
        var bar = new ProgressBar { Location = new Point(20, 58), Size = new Size(360, 18), Maximum = 1000 };
        form.Controls.Add(bar);
        Exception error = null;
        form.Shown += delegate
        {
            new Thread(() =>
            {
                try
                {
                    if (Directory.Exists(target)) Directory.Delete(target, true);       // an interrupted attempt
                    Directory.CreateDirectory(target);
                    string full = Path.GetFullPath(target) + Path.DirectorySeparatorChar;
                    using (Stream s = me.GetManifestResourceStream("payload"))
                    using (var zip = new ZipArchive(s, ZipArchiveMode.Read))
                    {
                        long total = 1, done = 0;
                        foreach (var e in zip.Entries) total += e.Length;
                        foreach (var e in zip.Entries)
                        {
                            string path = Path.GetFullPath(Path.Combine(target, e.FullName));
                            if (!path.StartsWith(full)) throw new InvalidDataException(e.FullName);
                            if (e.FullName.EndsWith("/")) continue;
                            Directory.CreateDirectory(Path.GetDirectoryName(path));
                            e.ExtractToFile(path, true);
                            done += e.Length;
                            int v = (int)(done * 1000 / total);
                            form.BeginInvoke((Action)(() => bar.Value = Math.Min(v, 1000)));
                        }
                    }
                    File.WriteAllText(mark, "ok");
                }
                catch (Exception e) { error = e; }
                form.BeginInvoke((Action)form.Close);
            }) { IsBackground = true }.Start();
        };
        Application.Run(form);
        if (error != null) throw new Exception(error.Message, error);
        return File.Exists(mark);
    }

    static void RemoveOld(string root, string keep)
    {
        foreach (string d in Directory.GetDirectories(root))
            if (!string.Equals(d, keep, StringComparison.OrdinalIgnoreCase))
                try { File.Delete(Path.Combine(d, "complet.txt")); Directory.Delete(d, true); } catch { }   // still running: next time
    }
}
