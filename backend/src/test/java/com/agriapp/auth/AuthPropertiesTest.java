package com.agriapp.auth;

import com.agriapp.auth.config.AuthProperties;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * AuthProperties 配置单元测试
 */
class AuthPropertiesTest {

    @Test
    void newAuthProperties_hasDefaultJwtValues() {
        AuthProperties props = new AuthProperties();

        assertNotNull(props.getJwt());
        assertEquals(120, props.getJwt().getAccessTokenMinutes());
        assertEquals(14, props.getJwt().getRefreshTokenDays());
        assertEquals("agriapp", props.getJwt().getIssuer());
    }

    @Test
    void newAuthProperties_hasDefaultSuperAdminValues() {
        AuthProperties props = new AuthProperties();

        assertNotNull(props.getSuperAdmin());
        assertFalse(props.getSuperAdmin().isEnabled());
        assertEquals("超级管理员", props.getSuperAdmin().getName());
    }

    @Test
    void jwtSetterGetter_worksCorrectly() {
        AuthProperties.Jwt jwt = new AuthProperties.Jwt();

        jwt.setSecret("test-secret");
        jwt.setAccessTokenMinutes(60);
        jwt.setRefreshTokenDays(7);
        jwt.setIssuer("test-issuer");

        assertEquals("test-secret", jwt.getSecret());
        assertEquals(60, jwt.getAccessTokenMinutes());
        assertEquals(7, jwt.getRefreshTokenDays());
        assertEquals("test-issuer", jwt.getIssuer());
    }

    @Test
    void superAdminSetterGetter_worksCorrectly() {
        AuthProperties.SuperAdmin superAdmin = new AuthProperties.SuperAdmin();

        superAdmin.setPhone("13800138000");
        superAdmin.setPassword("test-password");
        superAdmin.setName("测试管理员");
        superAdmin.setEnabled(true);

        assertEquals("13800138000", superAdmin.getPhone());
        assertEquals("test-password", superAdmin.getPassword());
        assertEquals("测试管理员", superAdmin.getName());
        assertTrue(superAdmin.isEnabled());
    }

    @Test
    void authPropertiesCanHoldNestedConfiguration() {
        AuthProperties props = new AuthProperties();

        AuthProperties.Jwt jwt = new AuthProperties.Jwt();
        jwt.setSecret("my-secret-key");
        jwt.setAccessTokenMinutes(240);
        props.setJwt(jwt);

        AuthProperties.SuperAdmin superAdmin = new AuthProperties.SuperAdmin();
        superAdmin.setPhone("13900001111");
        superAdmin.setPassword("admin123");
        superAdmin.setEnabled(true);
        props.setSuperAdmin(superAdmin);

        assertEquals("my-secret-key", props.getJwt().getSecret());
        assertEquals(240, props.getJwt().getAccessTokenMinutes());
        assertEquals("13900001111", props.getSuperAdmin().getPhone());
        assertEquals("admin123", props.getSuperAdmin().getPassword());
        assertTrue(props.getSuperAdmin().isEnabled());
    }
}
