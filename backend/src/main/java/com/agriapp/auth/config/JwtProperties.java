package com.agriapp.auth.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * JWT 配置属性类
 * 读取 application.yml 中 agri.jwt 配置段
 */
@Data
@Component
@ConfigurationProperties(prefix = "agri.auth.jwt")
public class JwtProperties {

    /**
     * JWT 签名密钥（至少 256 位）
     */
    private String secret = "agriAppDefaultSecretKey2026";

    /**
     * Access Token 过期时间（秒），默认 2 小时
     */
    private int accessTokenExpireSeconds = 7200;

    /**
     * Refresh Token 过期时间（秒），默认 7 天
     */
    private int refreshTokenExpireSeconds = 604800;

    /**
     * JWT 签发者
     */
    private String issuer = "agri-app";
}
