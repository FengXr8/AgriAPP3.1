import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

export default function UserAgreementScreen({ navigation }: { navigation: { goBack: () => void } }) {
  return (
    <View style={styles.page}>
      <View style={styles.header}>
        <TouchableOpacity style={styles.backButton} onPress={() => navigation.goBack()}>
          <Ionicons name="chevron-back" size={24} color="#333" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>用户协议</Text>
        <View style={styles.placeholder} />
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <Text style={styles.lastUpdated}>最后更新：2026年6月</Text>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>一、服务条款</Text>
          <Text style={styles.sectionContent}>
            欢迎使用农业智能辅助系统（以下简称"本应用"）。
          </Text>
          <Text style={styles.sectionContent}>
            本应用由开发团队提供，旨在为农户提供农业智能诊断、作物管理、天气预报等服务。
          </Text>
          <Text style={styles.sectionContent}>
            使用本应用即表示您同意本用户协议的所有条款和条件。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>二、用户义务</Text>
          <Text style={styles.sectionContent}>
            您承诺：
          </Text>
          <Text style={styles.sectionContent}>
            1. 提供真实、准确的注册信息。
          </Text>
          <Text style={styles.sectionContent}>
            2. 妥善保管账户和密码，不对第三方泄露。
          </Text>
          <Text style={styles.sectionContent}>
            3. 不使用本应用进行任何违法或侵权活动。
          </Text>
          <Text style={styles.sectionContent}>
            4. 不干扰本应用的正常运行，不进行恶意攻击。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>三、服务内容</Text>
          <Text style={styles.sectionContent}>
            本应用提供以下服务：
          </Text>
          <Text style={styles.sectionContent}>
            1. 作物管理：记录和管理您的作物种植信息。
          </Text>
          <Text style={styles.sectionContent}>
            2. 病虫害识别：通过拍照识别作物病虫害。
          </Text>
          <Text style={styles.sectionContent}>
            3. AI 问答：提供农业智能咨询服务。
          </Text>
          <Text style={styles.sectionContent}>
            4. 天气预报：提供当地天气信息和农事建议。
          </Text>
          <Text style={styles.sectionContent}>
            5. 农事记录：记录日常农事活动。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>四、服务限制</Text>
          <Text style={styles.sectionContent}>
            1. AI 诊断仅供参考：本应用提供的 AI 诊断结果仅供初步排查参考，不能替代专业农技人员的现场诊断。涉及农药使用时，请以登记产品标签和当地农技人员指导为准。
          </Text>
          <Text style={styles.sectionContent}>
            2. 服务中断：我们不保证服务的连续性，可能因维护、升级等原因暂停服务。
          </Text>
          <Text style={styles.sectionContent}>
            3. 数据准确性：天气数据、病虫害识别结果等信息可能存在误差，我们不保证其绝对准确性。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>五、知识产权</Text>
          <Text style={styles.sectionContent}>
            1. 本应用的软件、代码、界面设计等知识产权归开发团队所有。
          </Text>
          <Text style={styles.sectionContent}>
            2. 用户上传的图片和数据，用户保留所有权。
          </Text>
          <Text style={styles.sectionContent}>
            3. 用户同意我们可以使用上传的数据用于 AI 模型训练和服务优化，但不会公开用户身份信息。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>六、免责声明</Text>
          <Text style={styles.sectionContent}>
            1. 对于因使用本应用导致的任何损失，我们不承担责任。
          </Text>
          <Text style={styles.sectionContent}>
            2. AI 诊断结果仅供参考，用户应自行判断并承担决策后果。
          </Text>
          <Text style={styles.sectionContent}>
            3. 因网络故障、设备问题等不可抗力导致的服务中断，我们不承担责任。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>七、协议变更</Text>
          <Text style={styles.sectionContent}>
            我们可能会不定期更新本用户协议。更新后的协议将在应用内发布通知，继续使用即表示同意更新后的协议。
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>八、争议解决</Text>
          <Text style={styles.sectionContent}>
            本协议的解释和执行适用中华人民共和国法律。如发生争议，双方应协商解决；协商不成的，可向开发团队所在地法院提起诉讼。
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