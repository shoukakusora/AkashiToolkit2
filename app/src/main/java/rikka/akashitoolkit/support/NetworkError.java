package rikka.akashitoolkit.support;

import java.net.SocketTimeoutException;
import java.net.UnknownHostException;

import javax.net.ssl.SSLException;

/**
 * 把网络异常转换成用户能看懂的中文提示（避免界面直接抛出 "…:443" 之类的原始信息）。
 */
public final class NetworkError {

    private NetworkError() {
    }

    public static String friendly(Throwable throwable) {
        if (throwable == null) {
            return "操作失败，请稍后重试";
        }
        if (throwable instanceof UnknownHostException) {
            return "无法解析服务器地址，请检查网络或 DNS 设置";
        }
        if (throwable instanceof SocketTimeoutException) {
            return "连接超时，请稍后重试";
        }
        if (throwable instanceof SSLException) {
            return "安全连接失败，请检查网络环境后重试";
        }

        Throwable cause = throwable;
        while (cause != null) {
            if (cause instanceof UnknownHostException) {
                return "无法解析服务器地址，请检查网络或 DNS 设置";
            }
            if (cause instanceof SocketTimeoutException) {
                return "连接超时，请稍后重试";
            }
            cause = cause.getCause();
        }

        String message = throwable.getMessage() == null ? "" : throwable.getMessage().toLowerCase();
        if (message.contains("443") || message.contains("connect") || message.contains("timeout")
                || message.contains("network") || message.contains("econnrefused")
                || message.contains("unable to resolve") || message.contains("ssl")) {
            return "网络连接失败，请检查网络后重试";
        }
        return "操作失败，请稍后重试";
    }
}
