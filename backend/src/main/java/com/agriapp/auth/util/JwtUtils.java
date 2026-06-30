package com.agriapp.auth.util;

import com.agriapp.auth.config.JwtProperties;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Component;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;

/**
 * JWT 工具类
 * 提供 Token 的生成、验证、解析功能
 */
@Component
public class JwtUtils {

    private final JwtProperties jwtProperties;
    private final SecretKey signingKey;

    public JwtUtils(JwtProperties jwtProperties) {
        this.jwtProperties = jwtProperties;
        this.signingKey = Keys.hmacShaKeyFor(
                jwtProperties.getSecret().getBytes(StandardCharsets.UTF_8));
    }

    public JwtProperties getJwtProperties() {
        return jwtProperties;
    }

    /**
     * 生成 Access Token
     * @param userId 用户ID
     * @param phone 手机号
     * @param role 角色
     * @return Access Token
     */
    public String generateAccessToken(String userId, String phone, String role) {
        Date now = new Date();
        Date expiryDate = new Date(now.getTime() +
                jwtProperties.getAccessTokenExpireSeconds() * 1000L);

        return Jwts.builder()
                .setSubject(userId)
                .claim("phone", phone)
                .claim("role", role)
                .setIssuer(jwtProperties.getIssuer())
                .setIssuedAt(now)
                .setExpiration(expiryDate)
                .signWith(signingKey, SignatureAlgorithm.HS256)
                .compact();
    }

    /**
     * 生成 Refresh Token
     * @param userId 用户ID
     * @return Refresh Token
     */
    public String generateRefreshToken(String userId) {
        Date now = new Date();
        Date expiryDate = new Date(now.getTime() +
                jwtProperties.getRefreshTokenExpireSeconds() * 1000L);

        return Jwts.builder()
                .setSubject(userId)
                .setIssuer(jwtProperties.getIssuer())
                .setIssuedAt(now)
                .setExpiration(expiryDate)
                .signWith(signingKey, SignatureAlgorithm.HS256)
                .compact();
    }

    /**
     * 验证 Token 签名和过期时间
     * @param token JWT Token
     * @return true 表示有效
     */
    public boolean validateToken(String token) {
        try {
            Jwts.parserBuilder()
                    .setSigningKey(signingKey)
                    .build()
                    .parseClaimsJws(token);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * 从 Token 提取用户 ID（sub）
     * @param token JWT Token
     * @return 用户ID
     */
    public String extractUserId(String token) {
        Claims claims = extractAllClaims(token);
        return claims.getSubject();
    }

    /**
     * 从 Token 提取手机号
     * @param token JWT Token
     * @return 手机号
     */
    public String extractPhone(String token) {
        Claims claims = extractAllClaims(token);
        return claims.get("phone", String.class);
    }

    /**
     * 从 Token 提取角色
     * @param token JWT Token
     * @return 角色
     */
    public String extractRole(String token) {
        Claims claims = extractAllClaims(token);
        return claims.get("role", String.class);
    }

    /**
     * 提取过期时间
     * @param token JWT Token
     * @return 过期时间
     */
    public Date extractExpiration(String token) {
        Claims claims = extractAllClaims(token);
        return claims.getExpiration();
    }

    /**
     * 检查 Token 是否已过期
     * @param token JWT Token
     * @return true 表示已过期
     */
    public boolean isTokenExpired(String token) {
        try {
            Date expiration = extractExpiration(token);
            return expiration.before(new Date());
        } catch (Exception e) {
            return true;
        }
    }

    private Claims extractAllClaims(String token) {
        return Jwts.parserBuilder()
                .setSigningKey(signingKey)
                .build()
                .parseClaimsJws(token)
                .getBody();
    }
}
