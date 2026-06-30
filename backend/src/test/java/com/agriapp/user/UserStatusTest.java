package com.agriapp.user;

import com.agriapp.user.model.UserStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * UserStatus 枚举单元测试
 */
class UserStatusTest {

    // ==================== fromValue 标准值测试 ====================

    @Test
    void fromValue_active_returnsACTIVE() {
        assertEquals(UserStatus.ACTIVE, UserStatus.fromValue("active"));
    }

    @Test
    void fromValue_pending_returnsPENDING() {
        assertEquals(UserStatus.PENDING, UserStatus.fromValue("pending"));
    }

    @Test
    void fromValue_disabled_returnsDISABLED() {
        assertEquals(UserStatus.DISABLED, UserStatus.fromValue("disabled"));
    }

    @Test
    void fromValue_locked_returnsLOCKED() {
        assertEquals(UserStatus.LOCKED, UserStatus.fromValue("locked"));
    }

    @Test
    void fromValue_deleted_returnsDELETED() {
        assertEquals(UserStatus.DELETED, UserStatus.fromValue("deleted"));
    }

    // ==================== fromValue 大小写不敏感测试 ====================

    @Test
    void fromValue_upperCaseACTIVE_returnsACTIVE() {
        assertEquals(UserStatus.ACTIVE, UserStatus.fromValue("ACTIVE"));
    }

    @Test
    void fromValue_mixedCaseDisabled_returnsDISABLED() {
        assertEquals(UserStatus.DISABLED, UserStatus.fromValue("Disabled"));
    }

    @Test
    void fromValue_lowerCasePending_returnsPENDING() {
        assertEquals(UserStatus.PENDING, UserStatus.fromValue("pending"));
    }

    @Test
    void fromValue_upperCaseLocked_returnsLOCKED() {
        assertEquals(UserStatus.LOCKED, UserStatus.fromValue("LOCKED"));
    }

    @Test
    void fromValue_mixedCaseDeleted_returnsDELETED() {
        assertEquals(UserStatus.DELETED, UserStatus.fromValue("DeLeTeD"));
    }

    // ==================== fromValue trim 空白测试 ====================

    @Test
    void fromValue_trimmedLocked_returnsLOCKED() {
        assertEquals(UserStatus.LOCKED, UserStatus.fromValue(" locked "));
    }

    @Test
    void fromValue_trimmedActive_returnsACTIVE() {
        assertEquals(UserStatus.ACTIVE, UserStatus.fromValue("  active  "));
    }

    @Test
    void fromValue_trimmedDeleted_returnsDELETED() {
        assertEquals(UserStatus.DELETED, UserStatus.fromValue("\tdeleted\t"));
    }

    // ==================== fromValue 非法输入测试 ====================

    @Test
    void fromValue_null_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserStatus.fromValue(null)
        );
        assertEquals("UserStatus value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_emptyString_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserStatus.fromValue("")
        );
        assertEquals("UserStatus value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_blankString_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserStatus.fromValue("   ")
        );
        assertEquals("UserStatus value cannot be null or empty", exception.getMessage());
    }

    @Test
    void fromValue_unknownValue_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserStatus.fromValue("unknown")
        );
        assertEquals("Unknown UserStatus value: unknown", exception.getMessage());
    }

    @Test
    void fromValue_invalidStatus_throwsIllegalArgumentException() {
        IllegalArgumentException exception = assertThrows(
                IllegalArgumentException.class,
                () -> UserStatus.fromValue("banned")
        );
        assertEquals("Unknown UserStatus value: banned", exception.getMessage());
    }

    // ==================== canLogin 测试 ====================

    @Test
    void canLogin_active_returnsTrue() {
        assertTrue(UserStatus.ACTIVE.canLogin());
    }

    @Test
    void canLogin_pending_returnsFalse() {
        assertFalse(UserStatus.PENDING.canLogin());
    }

    @Test
    void canLogin_disabled_returnsFalse() {
        assertFalse(UserStatus.DISABLED.canLogin());
    }

    @Test
    void canLogin_locked_returnsFalse() {
        assertFalse(UserStatus.LOCKED.canLogin());
    }

    @Test
    void canLogin_deleted_returnsFalse() {
        assertFalse(UserStatus.DELETED.canLogin());
    }

    // ==================== getValue 测试 ====================

    @Test
    void getValue_active_returnsActive() {
        assertEquals("active", UserStatus.ACTIVE.getValue());
    }

    @Test
    void getValue_pending_returnsPending() {
        assertEquals("pending", UserStatus.PENDING.getValue());
    }

    @Test
    void getValue_deleted_returnsDeleted() {
        assertEquals("deleted", UserStatus.DELETED.getValue());
    }
}