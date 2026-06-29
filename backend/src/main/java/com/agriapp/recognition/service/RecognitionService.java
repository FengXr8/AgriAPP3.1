package com.agriapp.recognition.service;

import com.agriapp.recognition.config.RecognitionProperties;
import com.agriapp.recognition.dto.ControlSuggestionDTO;
import com.agriapp.recognition.dto.RecognitionResultDTO;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

import jakarta.annotation.PostConstruct;
import java.io.File;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URL;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.format.DateTimeFormatter;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

@Service
public class RecognitionService {

    private static final Logger log = LoggerFactory.getLogger(RecognitionService.class);
    private static final DateTimeFormatter DATETIME_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss'Z'");

    private final RecognitionProperties properties;
    private final RestClient restClient;
    private final JdbcTemplate jdbcTemplate;
    private final ObjectMapper objectMapper;

    private final AtomicLong idGenerator = new AtomicLong(100);

    private Process recognitionProcess;
    private boolean serviceStarted = false;

    public RecognitionService(RecognitionProperties properties, JdbcTemplate jdbcTemplate, ObjectMapper objectMapper) {
        this.properties = properties;
        this.jdbcTemplate = jdbcTemplate;
        this.objectMapper = objectMapper;
        this.restClient = buildRestClient();
        initMockData();
    }

    @PostConstruct
    public void init() {
        if (properties.isEnabled()) {
            ensureRecognitionServiceRunning();
        }
    }

    private void ensureRecognitionServiceRunning() {
        String healthUrl = properties.getBaseUrl() + "/health";
        
        if (isServiceAvailable(healthUrl)) {
            log.info("AI recognition service already running at {}", properties.getBaseUrl());
            serviceStarted = true;
            return;
        }

        log.info("AI recognition service not running, attempting to start...");
        
        try {
            startPythonService();
            
            int waitSeconds = 10;
            for (int i = 0; i < waitSeconds * 2; i++) {
                if (isServiceAvailable(healthUrl)) {
                    log.info("AI recognition service started successfully at {}", properties.getBaseUrl());
                    serviceStarted = true;
                    return;
                }
                Thread.sleep(500);
            }
            
            log.warn("AI recognition service failed to start within {} seconds, will use mock fallback", waitSeconds);
        } catch (Exception e) {
            log.warn("Failed to start AI recognition service: {}, will use mock fallback", e.getMessage());
        }
    }

    private boolean isServiceAvailable(String url) {
        try {
            HttpURLConnection conn = (HttpURLConnection) new URL(url).openConnection();
            conn.setConnectTimeout(2000);
            conn.setReadTimeout(2000);
            conn.setRequestMethod("GET");
            int responseCode = conn.getResponseCode();
            return responseCode == 200;
        } catch (Exception e) {
            return false;
        }
    }

    private void startPythonService() throws IOException {
        String pythonExecutable = findPythonExecutable();
        if (pythonExecutable == null) {
            throw new IOException("Python not found in PATH");
        }

        File workingDir = new File(".." + File.separator + "ai_recognition" + File.separator + "api");
        if (!workingDir.exists()) {
            workingDir = new File("ai_recognition" + File.separator + "api");
        }

        if (!workingDir.exists()) {
            throw new IOException("ai_recognition/api directory not found: " + workingDir.getAbsolutePath());
        }

        log.info("Starting Python recognition service: {} main.py in {}", pythonExecutable, workingDir.getAbsolutePath());

        ProcessBuilder pb = new ProcessBuilder(pythonExecutable, "main.py");
        pb.directory(workingDir);
        pb.redirectErrorStream(true);

        Map<String, String> env = pb.environment();
        env.put("RECOGNITION_MODE", "mock");

        recognitionProcess = pb.start();

        Thread shutdownHook = new Thread(() -> {
            if (recognitionProcess != null && recognitionProcess.isAlive()) {
                log.info("Stopping AI recognition service...");
                recognitionProcess.destroyForcibly();
            }
        });
        Runtime.getRuntime().addShutdownHook(shutdownHook);

        log.info("AI recognition service process started with PID: {}", getProcessId(recognitionProcess));
    }

    private String findPythonExecutable() {
        String[] candidates = {"python", "python3", "python.exe", "python3.exe"};
        for (String candidate : candidates) {
            try {
                Process process = new ProcessBuilder(candidate, "--version").start();
                if (process.waitFor() == 0) {
                    return candidate;
                }
            } catch (Exception e) {
                continue;
            }
        }
        return null;
    }

    private long getProcessId(Process process) {
        try {
            java.lang.reflect.Field pidField = process.getClass().getDeclaredField("pid");
            pidField.setAccessible(true);
            return pidField.getLong(process);
        } catch (Exception e) {
            return -1;
        }
    }

    private RestClient buildRestClient() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        int timeout = properties.getTimeoutSeconds() * 1000;
        factory.setConnectTimeout(timeout);
        factory.setReadTimeout(timeout);

        return RestClient.builder()
                .baseUrl(properties.getBaseUrl())
                .requestFactory(factory)
                .defaultHeader(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
                .build();
    }

    private void initMockData() {
        RecognitionResultDTO result1 = new RecognitionResultDTO();
        result1.setId("rec_001");
        result1.setImageUrl("https://example.com/rice-blast.jpg");
        result1.setCropType("水稻");
        result1.setDiseaseName("稻瘟病");
        result1.setConfidence(0.92);
        result1.setStatus("completed");
        result1.setDescription("水稻稻瘟病，主要危害叶片、茎节和穗部");
        result1.setSymptoms(Arrays.asList("叶片出现纺锤形病斑", "病斑中央灰白色，边缘褐色", "严重时叶片枯死"));
        result1.setSuggestion(createBlastSuggestion());
        result1.setCreatedAt("2026-06-15T14:30:00Z");
        saveResult(result1);

        RecognitionResultDTO result2 = new RecognitionResultDTO();
        result2.setId("rec_002");
        result2.setImageUrl("https://example.com/tomato-blight.jpg");
        result2.setCropType("番茄");
        result2.setDiseaseName("晚疫病");
        result2.setConfidence(0.88);
        result2.setStatus("completed");
        result2.setDescription("番茄晚疫病，是一种毁灭性的真菌病害");
        result2.setSymptoms(Arrays.asList("叶片出现水渍状病斑", "病斑迅速扩大变为褐色", "果实表面产生白色霉层"));
        result2.setSuggestion(createBlightSuggestion());
        result2.setCreatedAt("2026-06-14T10:20:00Z");
        saveResult(result2);

        RecognitionResultDTO result3 = new RecognitionResultDTO();
        result3.setId("rec_003");
        result3.setImageUrl("https://example.com/corn-rust.jpg");
        result3.setCropType("玉米");
        result3.setDiseaseName("玉米锈病");
        result3.setConfidence(0.85);
        result3.setStatus("completed");
        result3.setDescription("玉米锈病，主要危害叶片");
        result3.setSymptoms(Arrays.asList("叶片表面产生黄色粉末状夏孢子堆", "后期产生黑褐色冬孢子堆", "叶片提前枯死"));
        result3.setSuggestion(createRustSuggestion());
        result3.setCreatedAt("2026-06-13T16:45:00Z");
        saveResult(result3);
    }

    public RecognitionResultDTO recognize(MultipartFile file, String userId) {
        if (!properties.isEnabled()) {
            log.debug("Recognition is disabled, using mock");
            return createMockResult("disabled_mode");
        }

        if (!serviceStarted) {
            ensureRecognitionServiceRunning();
        }

        try {
            RecognitionResultDTO result = callAiRecognitionService(file, userId);
            result.setUserId(userId);
            saveResult(result);
            return result;
        } catch (Exception e) {
            log.warn("AI recognition service call failed: {}", e.getMessage());
            if (properties.isMockFallback()) {
                log.info("Falling back to mock mode");
                return createMockResult("fallback");
            }
            throw new RuntimeException("Recognition service unavailable", e);
        }
    }

    private RecognitionResultDTO callAiRecognitionService(MultipartFile file, String userId) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", file.getResource());
        body.add("userId", userId != null ? userId : "user_default");

        @SuppressWarnings("unchecked")
        Map<String, Object> response = restClient.post()
                .uri("/recognize")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(body)
                .retrieve()
                .body(Map.class);

        return convertToDTO(response);
    }

    private RecognitionResultDTO convertToDTO(Map<String, Object> response) {
        RecognitionResultDTO dto = new RecognitionResultDTO();
        dto.setId((String) response.get("id"));
        dto.setImageUrl((String) response.get("imageUrl"));
        dto.setCropType((String) response.get("cropType"));
        dto.setDiseaseName((String) response.get("diseaseName"));
        dto.setDiseaseId(response.get("diseaseId") != null ? ((Number) response.get("diseaseId")).intValue() : null);
        dto.setConfidence(response.get("confidence") != null ? ((Number) response.get("confidence")).doubleValue() : 0.0);
        dto.setDangerLevel((String) response.get("dangerLevel"));
        dto.setStatus((String) response.get("status"));
        dto.setDescription((String) response.get("description"));

        if (response.get("symptoms") instanceof List<?> symptoms) {
            @SuppressWarnings("unchecked")
            List<String> symptomList = (List<String>) symptoms;
            dto.setSymptoms(symptomList);
        } else {
            dto.setSymptoms(Collections.emptyList());
        }

        if (response.get("suggestion") instanceof Map<?, ?> suggestionMap) {
            @SuppressWarnings("unchecked")
            Map<String, Object> suggestion = (Map<String, Object>) suggestionMap;
            ControlSuggestionDTO sugDTO = new ControlSuggestionDTO();
            sugDTO.setSuggestionId((String) suggestion.get("suggestionId"));
            sugDTO.setDiseaseName((String) suggestion.get("diseaseName"));

            if (suggestion.get("preventionMethods") instanceof List<?> methods) {
                @SuppressWarnings("unchecked")
                List<String> methodList = (List<String>) methods;
                sugDTO.setPreventionMethods(methodList);
            } else {
                sugDTO.setPreventionMethods(Collections.emptyList());
            }

            if (suggestion.get("chemicalControls") instanceof List<?> chemicals) {
                @SuppressWarnings("unchecked")
                List<String> chemicalList = (List<String>) chemicals;
                sugDTO.setChemicalControls(chemicalList);
            } else {
                sugDTO.setChemicalControls(Collections.emptyList());
            }

            if (suggestion.get("biologicalControls") instanceof List<?> biologicals) {
                @SuppressWarnings("unchecked")
                List<String> biologicalList = (List<String>) biologicals;
                sugDTO.setBiologicalControls(biologicalList);
            } else {
                sugDTO.setBiologicalControls(Collections.emptyList());
            }

            sugDTO.setPrecautions((String) suggestion.get("precautions"));
            dto.setSuggestion(sugDTO);
        }

        dto.setCreatedAt((String) response.get("createdAt"));
        return dto;
    }

    private RecognitionResultDTO createMockResult(String reason) {
        String newId = "rec_" + idGenerator.getAndIncrement();
        RecognitionResultDTO result = new RecognitionResultDTO();
        result.setId(newId);
        result.setImageUrl("https://example.com/mock-" + newId + ".jpg");

        String[] diseases = {"稻瘟病", "晚疫病", "锈病", "白粉病"};
        String[] crops = {"水稻", "番茄", "玉米", "草莓"};
        int idx = (int) (Math.random() * diseases.length);

        result.setCropType(crops[idx]);
        result.setDiseaseName(diseases[idx]);
        result.setConfidence(0.85 + Math.random() * 0.13);
        result.setStatus("completed");
        result.setDescription("[Mock] " + diseases[idx] + "（" + crops[idx] + "）");

        ControlSuggestionDTO suggestion = createGenericSuggestion(diseases[idx]);
        result.setSuggestion(suggestion);
        result.setCreatedAt(java.time.LocalDateTime.now(java.time.ZoneId.of("Asia/Shanghai"))
                .format(java.time.format.DateTimeFormatter.ISO_LOCAL_DATE_TIME) + "Z");

        saveResult(result);
        return result;
    }

    private ControlSuggestionDTO createGenericSuggestion(String diseaseName) {
        ControlSuggestionDTO suggestion = new ControlSuggestionDTO();
        suggestion.setSuggestionId("sug_" + System.currentTimeMillis());
        suggestion.setDiseaseName(diseaseName);
        suggestion.setPreventionMethods(Arrays.asList("选用抗病品种", "合理施肥增强抗性", "及时清除病残体"));
        suggestion.setChemicalControls(Arrays.asList("建议咨询当地农技人员确定药剂", "注意轮换用药避免抗药性"));
        suggestion.setBiologicalControls(Arrays.asList("枯草芽孢杆菌", "木霉制剂"));
        suggestion.setPrecautions("识别结果仅供参考，请以实地诊断为准");
        return suggestion;
    }

    public RecognitionResultDTO getResult(String id) {
        try {
            return jdbcTemplate.query("""
                            SELECT id, user_id, image_url, crop_type, disease_name, disease_id,
                                   confidence, danger_level, status, description, symptoms_json,
                                   suggestion_json, created_at, updated_at
                            FROM agri_recognition_result
                            WHERE id = ? AND deleted = 0
                            """,
                    RECOGNITION_ROW_MAPPER,
                    id).stream().findFirst().orElse(null);
        } catch (Exception e) {
            log.warn("Failed to get recognition result from database: {}", e.getMessage());
            return null;
        }
    }

    public List<RecognitionResultDTO> getAllResults() {
        try {
            return jdbcTemplate.query("""
                            SELECT id, user_id, image_url, crop_type, disease_name, disease_id,
                                   confidence, danger_level, status, description, symptoms_json,
                                   suggestion_json, created_at, updated_at
                            FROM agri_recognition_result
                            WHERE deleted = 0
                            ORDER BY created_at DESC
                            """,
                    RECOGNITION_ROW_MAPPER);
        } catch (Exception e) {
            log.warn("Failed to get all recognition results from database: {}", e.getMessage());
            return Collections.emptyList();
        }
    }

    public void saveResult(RecognitionResultDTO result) {
        try {
            jdbcTemplate.update("""
                            INSERT INTO agri_recognition_result
                              (id, user_id, image_url, crop_type, disease_name, disease_id,
                               confidence, danger_level, status, description, symptoms_json,
                               suggestion_json, created_at, updated_at, deleted)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                            ON DUPLICATE KEY UPDATE
                              user_id = VALUES(user_id),
                              image_url = VALUES(image_url),
                              crop_type = VALUES(crop_type),
                              disease_name = VALUES(disease_name),
                              disease_id = VALUES(disease_id),
                              confidence = VALUES(confidence),
                              danger_level = VALUES(danger_level),
                              status = VALUES(status),
                              description = VALUES(description),
                              symptoms_json = VALUES(symptoms_json),
                              suggestion_json = VALUES(suggestion_json),
                              updated_at = VALUES(updated_at),
                              deleted = 0
                            """,
                    result.getId(),
                    result.getUserId(),
                    result.getImageUrl(),
                    result.getCropType(),
                    result.getDiseaseName(),
                    result.getDiseaseId(),
                    result.getConfidence(),
                    result.getDangerLevel(),
                    result.getStatus(),
                    result.getDescription(),
                    toJson(result.getSymptoms()),
                    toJson(result.getSuggestion()),
                    result.getCreatedAt(),
                    result.getCreatedAt());
        } catch (Exception e) {
            log.warn("Failed to save recognition result to database: {}", e.getMessage());
        }
    }

    private final RowMapper<RecognitionResultDTO> RECOGNITION_ROW_MAPPER = new RowMapper<RecognitionResultDTO>() {
        @Override
        public RecognitionResultDTO mapRow(ResultSet rs, int rowNum) throws SQLException {
            RecognitionResultDTO dto = new RecognitionResultDTO();
            dto.setId(rs.getString("id"));
            dto.setUserId(rs.getString("user_id"));
            dto.setImageUrl(rs.getString("image_url"));
            dto.setCropType(rs.getString("crop_type"));
            dto.setDiseaseName(rs.getString("disease_name"));
            dto.setDiseaseId(rs.getInt("disease_id"));
            dto.setConfidence(rs.getBigDecimal("confidence").doubleValue());
            dto.setDangerLevel(rs.getString("danger_level"));
            dto.setStatus(rs.getString("status"));
            dto.setDescription(rs.getString("description"));
            dto.setSymptoms(fromJsonList(rs.getString("symptoms_json")));
            dto.setSuggestion(fromJsonSuggestion(rs.getString("suggestion_json")));
            
            Timestamp createdAt = rs.getTimestamp("created_at");
            if (createdAt != null) {
                dto.setCreatedAt(createdAt.toLocalDateTime().format(DATETIME_FORMAT));
            }
            
            Timestamp updatedAt = rs.getTimestamp("updated_at");
            if (updatedAt != null) {
                dto.setUpdatedAt(updatedAt.toLocalDateTime().format(DATETIME_FORMAT));
            }
            
            return dto;
        }
    };

    private String toJson(Object value) {
        if (value == null) {
            return null;
        }
        try {
            return objectMapper.writeValueAsString(value);
        } catch (JsonProcessingException e) {
            return null;
        }
    }

    private List<String> fromJsonList(String value) {
        if (value == null || value.isBlank()) {
            return Collections.emptyList();
        }
        try {
            return objectMapper.readValue(value, new TypeReference<List<String>>() {});
        } catch (JsonProcessingException e) {
            return Collections.emptyList();
        }
    }

    private ControlSuggestionDTO fromJsonSuggestion(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return objectMapper.readValue(value, ControlSuggestionDTO.class);
        } catch (JsonProcessingException e) {
            return null;
        }
    }

    private ControlSuggestionDTO createBlastSuggestion() {
        ControlSuggestionDTO suggestion = new ControlSuggestionDTO();
        suggestion.setSuggestionId("sug_001");
        suggestion.setDiseaseName("稻瘟病");
        suggestion.setPreventionMethods(Arrays.asList("选用抗病品种", "合理施肥，避免偏施氮肥", "及时排水晒田", "种子消毒处理"));
        suggestion.setChemicalControls(Arrays.asList("75%肟菌·戊唑醇水分散粒剂 15-20g/亩", "40%稻瘟灵乳油 80-100ml/亩"));
        suggestion.setBiologicalControls(Arrays.asList("枯草芽孢杆菌", "春雷霉素"));
        suggestion.setPrecautions("收获后彻底清理病残体，减少病源");
        return suggestion;
    }

    private ControlSuggestionDTO createBlightSuggestion() {
        ControlSuggestionDTO suggestion = new ControlSuggestionDTO();
        suggestion.setSuggestionId("sug_002");
        suggestion.setDiseaseName("番茄晚疫病");
        suggestion.setPreventionMethods(Arrays.asList("选用抗病品种", "控制田间湿度，及时通风", "合理密植", "与非茄科作物轮作"));
        suggestion.setChemicalControls(Arrays.asList("72%霜脲·锰锌可湿性粉剂", "68%精甲霜·锰锌水分散粒剂"));
        suggestion.setBiologicalControls(Arrays.asList("寡雄腐霉菌", "木霉制剂"));
        suggestion.setPrecautions("发现病株立即拔除销毁");
        return suggestion;
    }

    private ControlSuggestionDTO createRustSuggestion() {
        ControlSuggestionDTO suggestion = new ControlSuggestionDTO();
        suggestion.setSuggestionId("sug_003");
        suggestion.setDiseaseName("玉米锈病");
        suggestion.setPreventionMethods(Arrays.asList("选用抗病品种", "适当早播", "合理施肥", "及时清除病残体"));
        suggestion.setChemicalControls(Arrays.asList("25%三唑酮可湿性粉剂", "12.5%烯唑醇可湿性粉剂"));
        suggestion.setBiologicalControls(Arrays.asList("井冈霉素A"));
        suggestion.setPrecautions("避免偏施氮肥，增施磷钾肥");
        return suggestion;
    }
}