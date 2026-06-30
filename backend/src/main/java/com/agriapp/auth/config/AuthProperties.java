package com.agriapp.auth.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * 认证配置属性
 */
@ConfigurationProperties(prefix = "agri.auth")
public class AuthProperties {

    private Jwt jwt = new Jwt();
    private SuperAdmin superAdmin = new SuperAdmin();

    public AuthProperties() {
    }

    public Jwt getJwt() {
        return jwt;
    }

    public void setJwt(Jwt jwt) {
        this.jwt = jwt;
    }

    public SuperAdmin getSuperAdmin() {
        return superAdmin;
    }

    public void setSuperAdmin(SuperAdmin superAdmin) {
        this.superAdmin = superAdmin;
    }

    /**
     * JWT 配置属性
     */
    public static class Jwt {

        private String secret;
        private long accessTokenMinutes = 120;
        private long refreshTokenDays = 14;
        private String issuer = "agriapp";

        public Jwt() {
        }

        public String getSecret() {
            return secret;
        }

        public void setSecret(String secret) {
            this.secret = secret;
        }

        public long getAccessTokenMinutes() {
            return accessTokenMinutes;
        }

        public void setAccessTokenMinutes(long accessTokenMinutes) {
            this.accessTokenMinutes = accessTokenMinutes;
        }

        public long getRefreshTokenDays() {
            return refreshTokenDays;
        }

        public void setRefreshTokenDays(long refreshTokenDays) {
            this.refreshTokenDays = refreshTokenDays;
        }

        public String getIssuer() {
            return issuer;
        }

        public void setIssuer(String issuer) {
            this.issuer = issuer;
        }
    }

    /**
     * 超级管理员配置属性
     */
    public static class SuperAdmin {

        private String phone;
        private String password;
        private String name = "超级管理员";
        private boolean enabled = false;

        public SuperAdmin() {
        }

        public String getPhone() {
            return phone;
        }

        public void setPhone(String phone) {
            this.phone = phone;
        }

        public String getPassword() {
            return password;
        }

        public void setPassword(String password) {
            this.password = password;
        }

        public String getName() {
            return name;
        }

        public void setName(String name) {
            this.name = name;
        }

        public boolean isEnabled() {
            return enabled;
        }

        public void setEnabled(boolean enabled) {
            this.enabled = enabled;
        }
    }
}
