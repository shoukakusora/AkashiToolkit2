package rikka.akashitoolkit.sync;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;

import rikka.akashitoolkit.support.ImageStore;

/**
 * 首页（最新更新 / 季节性 / 游戏情报）缩略图：从 wiki 的 thumb.php 拉取 800px 横幅，
 * 保存到 files/img/homeimg 后离线可用。
 */
final class HomeImageSync {

    private static final String TAG = "HomeImageSync";

    /** wiki 的缩略图接口，f=原始文件名，width=宽度。 */
    private static final String THUMB = "https://zh.kcwiki.cn/thumb.php?f=%s&width=800";

    private HomeImageSync() {
    }

    static void sync(Context context, JSONArray... arrays) {
        if (context == null) {
            return;
        }
        File dir = ImageStore.localFile(context, ImageStore.DIR_HOME, "placeholder").getParentFile();
        if (dir == null) {
            return;
        }
        if (!dir.exists() && !dir.mkdirs()) {
            return;
        }

        int ok = 0;
        for (JSONArray array : arrays) {
            if (array == null) {
                continue;
            }
            for (int i = 0; i < array.length(); i++) {
                JSONObject entry = array.optJSONObject(i);
                if (entry == null) {
                    continue;
                }
                JSONArray images = entry.optJSONArray("images");
                if (images == null || images.length() == 0) {
                    continue;
                }
                String name = images.optString(0, "");
                if (name.isEmpty()) {
                    continue;
                }
                String fileName = toJpgName(name);
                File target = new File(dir, fileName);
                if (target.exists() && target.length() > 500) {
                    continue;
                }
                if (download(name, target)) {
                    ok++;
                }
            }
        }
        Log.d(TAG, "home thumbs updated: " + ok);
    }

    private static String toJpgName(String name) {
        int dot = name.lastIndexOf('.');
        return (dot > 0 ? name.substring(0, dot) : name) + ".jpg";
    }

    private static boolean download(String name, File target) {
        String url;
        try {
            url = String.format(THUMB, URLEncoder.encode(name, "UTF-8").replace("+", "%20"));
        } catch (Exception e) {
            return false;
        }

        HttpURLConnection conn = null;
        try {
            conn = (HttpURLConnection) new URL(url).openConnection();
            conn.setConnectTimeout(15000);
            conn.setReadTimeout(30000);
            conn.setInstanceFollowRedirects(true);
            conn.setRequestProperty("User-Agent", "Mozilla/5.0 (AkashiToolkit)");
            conn.setRequestProperty("Referer", "https://zh.kcwiki.cn/");
            if (conn.getResponseCode() != 200) {
                return false;
            }

            InputStream is = conn.getInputStream();
            Bitmap bitmap;
            try {
                bitmap = BitmapFactory.decodeStream(is);
            } finally {
                is.close();
            }
            if (bitmap == null) {
                return false;
            }

            int width = bitmap.getWidth();
            if (width > 800) {
                int height = Math.max(1, bitmap.getHeight() * 800 / width);
                Bitmap scaled = Bitmap.createScaledBitmap(bitmap, 800, height, true);
                bitmap.recycle();
                bitmap = scaled;
            }

            ByteArrayOutputStream buffer = new ByteArrayOutputStream();
            bitmap.compress(Bitmap.CompressFormat.JPEG, 82, buffer);
            bitmap.recycle();

            FileOutputStream fos = new FileOutputStream(target);
            try {
                fos.write(buffer.toByteArray());
            } finally {
                fos.close();
            }
            return true;
        } catch (Exception e) {
            Log.w(TAG, "thumb failed: " + name, e);
            return false;
        } finally {
            if (conn != null) {
                conn.disconnect();
            }
        }
    }
}
