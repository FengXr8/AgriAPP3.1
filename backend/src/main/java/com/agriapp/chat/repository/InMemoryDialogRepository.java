package com.agriapp.chat.repository;

import com.agriapp.auth.util.CurrentUser;
import com.agriapp.chat.dto.IntelligentDialogDTO;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

@Repository
@Profile("!local")
public class InMemoryDialogRepository implements DialogRepository {

    private final ConcurrentHashMap<String, IntelligentDialogDTO> dialogs = new ConcurrentHashMap<>();
    private final CurrentUser currentUser;

    public InMemoryDialogRepository(CurrentUser currentUser) {
        this.currentUser = currentUser;
        initDefaultDialog();
    }

    private void initDefaultDialog() {
        IntelligentDialogDTO dialog = new IntelligentDialogDTO();
        dialog.setId("dialog_001");
        String userId = currentUser.getUserId();
        if (userId == null || userId.isBlank()) {
            userId = "user_001";
        }
        dialog.setUserId(userId);
        dialog.setRoleType("expert");
        dialog.setScene("diagnosis");
        dialog.setTitle("Agricultural diagnosis chat");
        dialog.setStatus("active");
        String now = now();
        dialog.setStartTime(now);
        dialog.setCreatedAt(now);
        dialog.setUpdatedAt(now);
        dialog.setLastMessageTime(now.substring(11, 16));
        dialogs.put(dialog.getId(), dialog);
    }

    @Override
    public IntelligentDialogDTO save(IntelligentDialogDTO dialog) {
        dialogs.put(dialog.getId(), dialog);
        return dialog;
    }

    @Override
    public Optional<IntelligentDialogDTO> findById(String dialogId) {
        return Optional.ofNullable(dialogs.get(dialogId));
    }

    private String now() {
        return LocalDateTime.now(ZoneId.of("Asia/Shanghai")).format(DateTimeFormatter.ISO_LOCAL_DATE_TIME);
    }
}
