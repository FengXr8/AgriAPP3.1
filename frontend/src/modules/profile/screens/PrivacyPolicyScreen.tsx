import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

export default function PrivacyPolicyScreen({ navigation }: { navigation: { goBack: () => void } }) {
  return (
    <View style={styles.page}>
      <View style={styles.header}>
        <TouchableOpacity style={styles.backButton} onPress={() => navigation.goBack()}>
          <Ionicons name="chevron-back" size={24} color="#333" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>隐私政策</Text>
        <View style={styles.placeholder} />
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <Text style={styles.lastUpdated}>最后更新：2026年6月</Text>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>一、我们收集的信息</Text>
          <Text style={styles.sectionContent}>
            我们会收集您在使用我们服务过程中提供的信息，包括但不限于：
          </Text>
          <Text style={styles.sectionContent}>
            1. 用户注册信息：包括您的姓名、联系方式等基本信息。
          </Text>
          <Text style={styles.sectionContent}>
            2. 农场信息：您提供的农场名称、位置、作物种类等农业相关数据。
          </Text>
          <Text style={styles.sectionContent}>
            3. 使用数据：您使用本应用的行为记录，包括功能使用频率、访问页面等。
          </Text>
          <Text style={styles.sectionContent}>
            4. 图片信息：您上传的作物照片、病虫害照片等图像数据。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>二、信息使用目的</Text>
          <Text style={styles.sectionContent}>
            我们收集的信息将用于以下目的：
          </Text>
          <Text style={styles.sectionContent}>
            1. 提供和优化服务：为您提供农业智能诊断、作物管理、天气预报等核心功能。
          </Text>
          <Text style={styles.sectionContent}>
            2. AI 分析：将您提供的图片和描述用于 AI 病虫害识别和智能问答服务。
          </Text>
          <Text style={styles.sectionContent}>
            3. 数据统计：分析用户行为和服务使用情况，改进产品体验。
          </Text>
          <Text style={styles.sectionContent}>
            4. 安全保障：保护用户账户安全和数据安全。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>三、信息保护措施</Text>
          <Text style={styles.sectionContent}>
            我们采用多种安全技术和措施保护您的个人信息：
          </Text>
          <Text style={styles.sectionContent}>
            1. 数据加密：传输和存储过程中使用加密技术。
          </Text>
          <Text style={styles.sectionContent}>
            2. 访问控制：仅授权人员可以访问敏感数据。
          </Text>
          <Text style={styles.sectionContent}>
            3. 安全审计：定期进行安全检查和漏洞扫描。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>四、信息共享</Text>
          <Text style={styles.sectionContent}>
            我们不会向第三方出售您的个人信息。在以下情况下可能共享信息：
          </Text>
          <Text style={styles.sectionContent}>
            1. 您明确同意的情况下。
          </Text>
          <Text style={styles.sectionContent}>
            2. 法律要求或政府部门依法调取。
          </Text>
          <Text style={styles.sectionContent}>
            3. 与信任的合作伙伴共享用于提供服务（如天气数据、AI 服务）。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>五、用户权利</Text>
          <Text style={styles.sectionContent}>
            您有权：
          </Text>
          <Text style={styles.sectionContent}>
            1. 访问和更正您的个人信息。
          </Text>
          <Text style={styles.sectionContent}>
            2. 删除您的账户和相关数据。
          </Text>
          <Text style={styles.sectionContent}>
            3. 撤回同意收集和使用您的信息。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>六、隐私政策更新</Text>
          <Text style={styles.sectionContent}>
            我们可能会不定期更新本隐私政策。更新后的政策将在应用内发布通知。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>七、联系方式</Text>
          <Text style={styles.sectionContent}>
            如果您对隐私政策有任何疑问或建议，请通过应用内反馈渠道联系我们。
          </Text>
        </View>

        <View style={styles.footerSpace} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  page: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingTop: 40,
    paddingBottom: 12,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  backButton: {
    padding: 8,
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  placeholder: {
    width: 40,
  },
  content: {
    flex: 1,
    padding: 16,
  },
  lastUpdated: {
    fontSize: 12,
    color: '#999',
    textAlign: 'center',
    marginBottom: 20,
  },
  section: {
    marginBottom: 24,
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 4,
  },
  sectionTitle: {
    fontSize: 15,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 12,
  },
  sectionContent: {
    fontSize: 14,
    color: '#555',
    lineHeight: 22,
    marginBottom: 8,
  },
  footerSpace: {
    height: 30,
  },
});