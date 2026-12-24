package shaggy.helper;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.net.Uri;
import android.os.*;
import android.view.View;
import android.widget.*;
import java.io.*;
import java.util.*;
import java.util.jar.*;
/** Finds the Shaggy Cat app files on the phone, reads each one through to see whether the copy is whole, starts the phone's own installer and says why it refused. */
public class Main extends Activity {
    private LinearLayout box; private TextView top; private File chosen;
    private TextView text(String s, int size, int colour) { TextView t = new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(colour); t.setPadding(0, 6, 0, 6); return t; }
    @Override public void onCreate(Bundle b) {
        super.onCreate(b); ScrollView s = new ScrollView(this); box = new LinearLayout(this); box.setOrientation(LinearLayout.VERTICAL); box.setPadding(28, 20, 28, 28); s.addView(box); s.setBackgroundColor(0xff1b2a4a); setContentView(s); look();
    }
    private long free(File f) { try { StatFs s = new StatFs(f.getPath()); return (long) s.getAvailableBlocks() * s.getBlockSize() >> 20; } catch (Throwable e) { return -1; } }
    private void look() {
        box.removeAllViews(); box.addView(text("Shaggy Helper", 28, 0xffffd45a)); box.addView(text(Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + ", " + Build.CPU_ABI + "\nFree for apps: " + free(Environment.getDataDirectory()) + " MB", 16, 0xffd0dcf4));
        top = text("Looking for the game files...", 18, 0xffffffff); box.addView(top);
        new Thread() { @Override public void run() {
            final ArrayList<File> l = new ArrayList<File>(); HashSet<String> seen = new HashSet<String>(); LinkedHashSet<File> r = new LinkedHashSet<File>(); r.add(Environment.getExternalStorageDirectory()); for (String p : new String[] { "/mnt/sdcard", "/mnt/extSdCard", "/mnt/sdcard/external_sd", "/storage/extSdCard", "/storage/sdcard0", "/storage/sdcard1", "/mnt/external_sd" }) r.add(new File(p));
            for (File f : r) find(f, 0, l, seen); done(l);
        } }.start();
    }
    private void find(File d, int deep, ArrayList<File> l, HashSet<String> seen) {
        File[] a = d.listFiles(); if (a == null) return;
        for (File f : a) if (f.isDirectory()) { if (deep < 5 && !f.getName().equals("Android")) find(f, deep + 1, l, seen); } else { String n = f.getName().toLowerCase(Locale.US); if (n.contains("shaggy") && n.contains(".apk") && !n.contains("helper") && seen.add(n + f.length() + "/" + f.lastModified())) l.add(f); }
    }
    private void done(final ArrayList<File> l) {
        runOnUiThread(new Runnable() { @Override public void run() {
            top.setText(l.isEmpty() ? "No Shaggy Cat file found. Copy the .apk onto the phone (its name must still have \"shaggy\" in it), then press LOOK AGAIN." : "Checking " + l.size() + (l.size() == 1 ? " file..." : " files...")); Button b = new Button(Main.this); b.setText("LOOK AGAIN"); b.setOnClickListener(new View.OnClickListener() { @Override public void onClick(View v) { look(); } }); box.addView(b); } });
        for (final File f : l) { final String w = check(f); runOnUiThread(new Runnable() { @Override public void run() { show(f, w); } }); }
        if (!l.isEmpty()) runOnUiThread(new Runnable() { @Override public void run() { top.setText("Done checking."); } });
    }
    /** null: every part of the file is as it was when it was made */
    private String check(File f) {
        JarFile j = null; try {
            j = new JarFile(f, true); byte[] b = new byte[65536]; int n = 0; JarEntry m = null;
            for (Enumeration<JarEntry> e = j.entries(); e.hasMoreElements();) { JarEntry x = e.nextElement(); if (x.isDirectory()) continue; InputStream i = j.getInputStream(x); while (i.read(b) >= 0) { } i.close(); n++; if (!x.getName().startsWith("META-INF/") && x.getCertificates() == null) return "part " + x.getName() + " is not signed"; }
            return n == 0 ? "it is empty" : null;
        } catch (Throwable e) { String s = String.valueOf(e.getMessage()); return s.length() > 90 ? s.substring(0, 90) : s; } finally { try { if (j != null) j.close(); } catch (IOException e) { } }
    }
    private void show(final File f, String wrong) {
        PackageInfo p = null; try { p = getPackageManager().getPackageArchiveInfo(f.getPath(), 0); } catch (Throwable e) { }
        box.addView(text(f.getName(), 20, 0xffffffff)); box.addView(text("in " + f.getParent() + "\n" + f.length() + " bytes" + (p == null ? "" : ", version " + p.versionName), 14, 0xffa8b8d8));
        if (wrong != null) { box.addView(text("This copy is DAMAGED. Delete it and copy the file again, best with a USB cable or a memory card.", 18, 0xffff8a7a)); box.addView(text(wrong, 12, 0xffa8b8d8)); return; }
        box.addView(text("This copy is whole.", 18, 0xff8af08a)); Button b = new Button(this); b.setText("INSTALL"); b.setOnClickListener(new View.OnClickListener() { @Override public void onClick(View v) {
            chosen = f; try { Intent i = new Intent("android.intent.action.INSTALL_PACKAGE"); i.setData(Uri.fromFile(f)); i.putExtra("android.intent.extra.RETURN_RESULT", true); Intent own = new Intent(i); own.setClassName("com.android.packageinstaller", "com.android.packageinstaller.PackageInstallerActivity"); try { startActivityForResult(own, 1); } catch (Throwable e) { startActivityForResult(i, 1); } } catch (Throwable e) { say("The installer did not start: " + e); } } }); box.addView(b);
    }
    private void say(String s) { box.addView(text(s, 20, 0xffffe08a), 2); ((ScrollView) box.getParent()).scrollTo(0, 0); }
    @Override protected void onActivityResult(int q, int r, Intent i) {
        int c = i == null ? 0 : i.getIntExtra("android.intent.extra.INSTALL_RESULT", 0); String n = chosen == null ? "The game" : chosen.getName();
        if (r == RESULT_OK || c == 1) say(n + " is INSTALLED. You will find it among your apps."); else if (r == RESULT_CANCELED && c == 0) say("Not installed: it was stopped before the end."); else say(n + " was refused. Reason " + c + ": " + why(c));
    }
    private String why(int c) {
        switch (c) {
            case -1: return "it is installed already."; case -2: case -101: return "the file is not a proper app file."; case -3: return "the place it lies in cannot be read."; case -4: return "too little free space. Make room for at least 500 MB."; case -5: case -7: case -8: case -104: return "an older copy with another signature is in the way. Remove it under Settings, Application manager.";
            case -11: return "the program part could not be prepared (often too little space)."; case -12: return "this Android is too old for it."; case -16: return "it has no program for this processor."; case -18: return "the file could not be copied into the phone."; case -19: return "the place chosen for apps does not work."; case -20: return "the memory card cannot be reached."; case -24: return "leftovers of an older copy are in the way. Restart the phone and try again."; case -25: return "a newer version is installed already."; case -103: case -105: return "the file was changed on the way (damaged copy)."; case -110: return "an error inside the phone. Restart it and try again."; default: return "unknown to me. Please send me this number."; }
    }
}
