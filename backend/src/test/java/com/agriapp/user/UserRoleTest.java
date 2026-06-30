package com.agriapp.user;

import com.agriapp.user.model.UserRole;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * UserRole 枚举单元测试
 */
class UserRoleTest {

    // ==================== fromValue 标准值测试 ====================

    @Test
    void fromValue_farmer_returnsFARMER() {
        assertEquals(UserRole.FARMER, UserRole.fromValue("farmer"));
    }

    @Test
    void fromValue_expert_returnsEXPERT() {
        assertEquals(UserRole.EXPERT, UserRole.fromValue("expert"));
    }

    @Test
    void fromValue_enterprise_returnsENTERPRISE() {
        assertEquals(UserRole.ENTERPRISE, UserRole.fromValue("enterprise"));
    }

    @Test
    void fromValue_admin_returnsADMIN() {
        assertEquals(UserRole.ADMIN, UserRole.fromValue("admin"));
    }

    @Test
    void fromValue_super_admin_returnsSUPER_ADMIN() {
        assertEquals(UserRole.SUPER_ADMIN, UserRole.fromValue("super_admin"));
    }

    // ==================== fromValue 大小写不敏感测试 ====================

    @Test
    void fromValue_upperCaseFARMER_returnsFARMER() {
        assertEquals(UserRole.FARMER, UserRole.fromValue("FARMER"));
    }

    @Test
    void fromValue_mixedCaseSuper_Admin_returnsSUPER_ADMIN() {
        assertEquals(UserRole.SUPER_ADMIN, UserRole.fromValue("Super_Admin"));
    }

    @Test
    void fromValue_lowerCaseAdmin_returnsADMIN() {
        assertEquals(UserRole.ADMIN, UserRole.fromValue("admin"));
    }

    @Test
    void fromValue_mixedCaseExpert_returnsEXPERT() {
        assertEquals(UserRole.EXPERT, UserRole.fromValue("EXPERT"));
    }

    // ==================== fromValue trim 空白测试 ====================

    @Test
    void fromValue_trimmedAdmin_returnsADMIN() {
        assertEquals(UserRole.ADMIN, UserRole.fromValue(" admin "));
    }

    @Test
    void fromValue_trimmedSuper_Admin_returnsSUPER_ADMIN() {
        assertEquals(UserRole.SUPER_ADMIN, UserRole.fromValue(" super_admin "));
    }

    @Test
    void fromValue_trimmedFarmer_returnsFARMER() {
        assertEquals(UserRole.FARMER, UserRole.fromValue("  farmer  "));
    }

    // ==================== fromValue 非法输入测试 ====================

    @Test
    void fromValue_null_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserRole.fromValue(null)
        );
        assertEquals("UserRole value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_emptyString_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserRole.fromValue("")
        );
        assertEquals("UserRole value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_blankString_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserRole.fromValue("   ")
        );
        assertEquals("UserRole value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_unknownValue_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserRole.fromValue("unknown")
        );
        assertEquals("Unknown UserRole value: unknown", exception.getMessage());
    }

    @Test
    void fromValue_invalidRole_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserRole.fromValue("superuser")
        );
        assertEquals("Unknown UserRole value: superuser", exception.getMessage());
    }

    // ==================== isAdmin 测试 ====================

    @Test
    void isAdmin_admin_returnsTrue() {
        assertTrue(UserRole.ADMIN.isAdmin());
    }

    @Test
    void isAdmin_superAdmin_returnsTrue() {
        assertTrue(UserRole.SUPER_ADMIN.isAdmin());
    }

    @Test
    void isAdmin_farmer_returnsFalse() {
        assertFalse(UserRole.FARMER.isAdmin());
    }

    @Test
    void isAdmin_expert_returnsFalse() {
        assertFalse(UserRole.EXPERT.isAdmin());
    }

    @Test
    void isAdmin_enterprise_returnsFalse() {
        assertFalse(UserRole.ENTERPRISE.isAdmin());
    }

    // ==================== isSuperAdmin 测试 ====================

    @Test
    void isSuperAdmin_superAdmin_returnsTrue() {
        assertTrue(UserRole.SUPER_ADMIN.isSuperAdmin());
    }

    @Test
    void isSuperAdmin_admin_returnsFalse() {
        assertFalse(UserRole.ADMIN.isSuperAdmin());
    }

    @Test
    void isSuperAdmin_farmer_returnsFalse() {
        assertFalse(UserRole.FARMER.isSuperAdmin());
    }

    @Test
    void isSuperAdmin_expert_returnsFalse() {
        assertFalse(UserRole.EXPERT.isSuperAdmin());
    }

    @Test
    void isSuperAdmin_enterprise_returnsFalse() {
        assertFalse(UserRole.ENTERPRISE.isSuperAdmin());
    }

    // ==================== getValue 测试 ====================

    @Test
    void getValue_farmer_returnsFarmer() {
        assertEquals("farmer", UserRole.FARMER.getValue());
    }

    @Test
    void getValue_superAdmin_returnsSuper_Admin() {
        assertEquals("super_admin", UserRole.SUPER_ADMIN.getValue());
    }
}