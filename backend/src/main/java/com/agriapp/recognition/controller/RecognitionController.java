package com.agriapp.recognition.controller;

import com.agriapp.common.ApiResponse;
import com.agriapp.recognition.dto.ControlSuggestionDTO;
import com.agriapp.recognition.dto.RecognitionResultDTO;
import com.agriapp.recognition.service.RecognitionService;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Arrays;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

@RestController
@RequestMapping("/api/recognitions")
public class RecognitionController {

    private final RecognitionService recognitionService;
    private final AtomicLong mockIdGenerator = new AtomicLong(1000);

    public RecognitionController(RecognitionService recognitionService) {
        this.recognitionService = recognitionService;
    }

    @GetMapping
    public ApiResponse<List<RecognitionResultDTO>> getHistory() {
        List<RecognitionResultDTO> results = recognitionService.getAllResults();
        return ApiResponse.success(results);
    }

    @GetMapping("/{id}")
    public ApiResponse<RecognitionResultDTO> getResult(@PathVariable String id) {
        RecognitionResultDTO result = recognitionService.getResult(id);
        if (result == null) {
            return ApiResponse.error(404, "Recognition result not found");
        }
        return ApiResponse.success(result);
    }

    @PostMapping("/upload")
    public ApiResponse<RecognitionResultDTO> uploadImage(
            @RequestParam("file") MultipartFile file,
            @RequestParam(value = "userId", required = false) String userId) {
        if (file.isEmpty()) {
            return ApiResponse.error(400, "File is empty");
        }
        try {
            RecognitionResultDTO result = recognitionService.recognize(file, userId);
            return ApiResponse.success(result);
        } catch (Exception e) {
            return ApiResponse.error(500, "Recognition failed: " + e.getMessage());
        }
    }

    @PostMapping("/mock")
    public ApiResponse<RecognitionResultDTO> mockUpload(@RequestBody(required = false) java.util.Map<String, String> body) {
        String newId = "rec_" + mockIdGenerator.getAndIncrement();
        RecognitionResultDTO result = new RecognitionResultDTO();
        result.setId(newId);
        result.setImageUrl("https://example.com/mock-upload-" + newId + ".jpg");

        String source = body != null ? body.getOrDefault("source", "camera") : "camera";
        String diseaseName;
        String cropType;
        String description;
        if ("album".equals(source)) {
            diseaseName = "验收测试-相册识别成功";
            cropType = "番茄";
            description = "这是后端 album mock 返回的测试识别结果";
        } else {
            diseaseName = "验收测试-拍照识别成功";
            cropType = "水稻";
            description = "这是后端 camera mock 返回的测试识别结果";
        }

        result.setCropType(cropType);
        result.setDiseaseName(diseaseName);
        result.setConfidence(0.92);
        result.setStatus("completed");
        result.setDescription(description);
        result.setSymptoms(Arrays.asList("后端测试症状1", "后端测试症状2"));

        ControlSuggestionDTO testSuggestion = new ControlSuggestionDTO();
        testSuggestion.setSuggestionId("sug_test_" + newId);
        testSuggestion.setDiseaseName(diseaseName);
        testSuggestion.setPreventionMethods(Arrays.asList(
                "后端测试预防方法1",
                "后端测试预防方法2"
        ));
        testSuggestion.setChemicalControls(Arrays.asList(
                "后端测试化学防治1",
                "后端测试化学防治2"
        ));
        testSuggestion.setBiologicalControls(Arrays.asList(
                "后端测试生物防治"
        ));
        testSuggestion.setPrecautions("后端测试注意事项");
        result.setSuggestion(testSuggestion);

        recognitionService.saveResult(result);
        return ApiResponse.success(result);
    }
}