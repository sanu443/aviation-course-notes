// Single-file launcher. Unpacks the embedded application once per version into
// %LOCALAPPDATA%\AsistentPPL\program\<version> and starts it. Compiled with the csc.exe that ships with Windows.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Asistent Aeroclubul României")]
[assembly: AssemblyProduct("Asistent Aeroclubul României")]
[assembly: AssemblyVersion("1.0.0.0")]

static class Launcher
{
    const string Exe = "AsistentPPL.exe";

    [STAThread]
    static int Main(string[] args)
    {
        Application.EnableVisualStyles();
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
            psi.Arguments = string.Join(" ", Array.ConvertAll(args, a => "\"" + a.Replace("\"", "") + "\""));
            Process.Start(psi);
            if (first) RemoveOld(root, target);
            return 0;
        }
        catch (Exception e)
        {
            MessageBox.Show("Aplicația nu a putut porni.\n\n" + e.Message + "\n\nDacă antivirusul sau o regulă a companiei a blocat-o, " +
                "cereți departamentului IT să permită folderul:\n" + root, "Asistent Aeroclubul României", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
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
