<template>
  <div class="dashboard">
    <el-container>
      <el-header>
        <div class="header-content">
          <h2>教师端 - 个性化学习系统</h2>
          <div>
            <span>{{ user?.name }}</span>
            <el-button type="danger" size="small" @click="logout" style="margin-left:10px">退出</el-button>
          </div>
        </div>
      </el-header>

      <el-main>
        <el-tabs v-model="activeTab" @tab-change="onTabChange">
          <el-tab-pane label="知识点管理" name="knowledge">
            <el-card>
              <template #header>
                <div style="display:flex;justify-content:space-between;align-items:center">
                  <span>知识点列表</span>
                  <el-button type="primary" @click="showAddDialog = true">添加知识点</el-button>
                </div>
              </template>
              <el-table :data="knowledgePoints" stripe>
                <el-table-column prop="title" label="标题" />
                <el-table-column prop="subject" label="科目" width="120" />
                <el-table-column prop="difficulty" label="难度" width="100">
                  <template #default="{ row }">
                    <el-rate :model-value="row.difficulty" disabled :max="5" size="small" />
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="250">
                  <template #default="{ row }">
                    <el-button size="small" type="success" @click="generateQuestions(row)" :loading="row._generating">
                      AI生成题目
                    </el-button>
                    <el-button size="small" type="danger" @click="deleteKP(row.id)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-if="knowledgePoints.length === 0" description="暂无知识点" />
            </el-card>
          </el-tab-pane>

          <el-tab-pane label="学生反馈" name="feedback">
            <el-card>
              <template #header>
                <div style="display:flex;justify-content:space-between;align-items:center">
                  <span>学生薄弱知识点反馈</span>
                  <el-button type="primary" size="small" @click="refreshFeedback" :loading="refreshing">刷新数据</el-button>
                </div>
              </template>
              <el-table :data="students" stripe v-loading="refreshing">
                <el-table-column prop="name" label="学生姓名" />
                <el-table-column prop="exam_count" label="考试次数" width="100" />
                <el-table-column prop="avg_score" label="平均分" width="100">
                  <template #default="{ row }">{{ row.avg_score }}分</template>
                </el-table-column>
                <el-table-column prop="weak_points_count" label="薄弱点数" width="100" />
                <el-table-column label="操作" width="120">
                  <template #default="{ row }">
                    <el-button size="small" @click="viewStudentDetail(row)">查看详情</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-if="!refreshing && students.length === 0" description="暂无学生数据" />
            </el-card>

            <el-dialog v-model="showStudentDetail" title="学生薄弱知识点详情" width="600px">
              <el-table :data="studentWeakPoints" stripe>
                <el-table-column prop="knowledge_point_title" label="知识点" />
                <el-table-column prop="error_count" label="错误次数" width="100" />
                <el-table-column label="掌握程度" width="200">
                  <template #default="{ row }">
                    <el-progress :percentage="Math.round(row.mastery_level * 100)" />
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-if="studentWeakPoints.length === 0" description="该学生暂无薄弱知识点记录" />
            </el-dialog>
          </el-tab-pane>

          <el-tab-pane label="题库管理" name="questions">
            <el-card>
              <template #header>已生成题目列表</template>
              <el-table :data="questions" stripe>
                <el-table-column prop="question_text" label="题目" show-overflow-tooltip />
                <el-table-column prop="correct_answer" label="答案" width="80" />
                <el-table-column prop="difficulty" label="难度" width="80" />
                <el-table-column prop="is_diagnostic" label="摸底题" width="80">
                  <template #default="{ row }">{{ row.is_diagnostic ? '是' : '否' }}</template>
                </el-table-column>
              </el-table>
              <el-empty v-if="questions.length === 0" description="暂无题目，请先添加知识点并生成题目" />
            </el-card>
          </el-tab-pane>
        </el-tabs>

        <!-- Add Knowledge Point Dialog -->
        <el-dialog v-model="showAddDialog" title="添加知识点" width="600px">
          <el-form :model="newKP" label-width="80px">
            <el-form-item label="标题">
              <el-input v-model="newKP.title" placeholder="输入知识点标题" />
            </el-form-item>
            <el-form-item label="科目">
              <el-input v-model="newKP.subject" placeholder="如：数学、物理、英语" />
            </el-form-item>
            <el-form-item label="难度">
              <el-rate v-model="newKP.difficulty" :max="5" />
            </el-form-item>
            <el-form-item label="内容">
              <el-input v-model="newKP.content" type="textarea" :rows="6" placeholder="详细描述知识点内容，AI将根据此内容生成题目" />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showAddDialog = false">取消</el-button>
            <el-button type="primary" @click="addKnowledgePoint" :loading="saving">保存</el-button>
          </template>
        </el-dialog>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../utils/api'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
const activeTab = ref('knowledge')
const saving = ref(false)
const refreshing = ref(false)
const showAddDialog = ref(false)
const showStudentDetail = ref(false)

const knowledgePoints = ref([])
const questions = ref([])
const students = ref([])
const studentWeakPoints = ref([])

const newKP = ref({ title: '', content: '', subject: '', difficulty: 3 })

const loadKnowledgePoints = async () => {
  try { knowledgePoints.value = await api.get('/knowledge-points') } catch (e) { console.error(e) }
}

const loadQuestions = async () => {
  try { questions.value = await api.get('/questions') } catch (e) { console.error(e) }
}

const loadStudents = async () => {
  try { students.value = await api.get('/teacher/students') } catch (e) { console.error(e) }
}

const refreshFeedback = async () => {
  refreshing.value = true
  try {
    await loadStudents()
  } finally {
    refreshing.value = false
  }
}

const onTabChange = (tab) => {
  if (tab === 'feedback') {
    refreshFeedback()
  } else if (tab === 'questions') {
    loadQuestions()
  } else if (tab === 'knowledge') {
    loadKnowledgePoints()
  }
}

const addKnowledgePoint = async () => {
  if (!newKP.value.title || !newKP.value.content || !newKP.value.subject) {
    ElMessage.warning('请填写完整信息')
    return
  }
  saving.value = true
  try {
    await api.post('/knowledge-points', newKP.value)
    ElMessage.success('添加成功')
    showAddDialog.value = false
    newKP.value = { title: '', content: '', subject: '', difficulty: 3 }
    await loadKnowledgePoints()
  } catch (e) {
    ElMessage.error(e.detail || 'Failed')
  } finally {
    saving.value = false
  }
}

const deleteKP = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除此知识点？', '提示', { type: 'warning' })
    await api.delete(`/knowledge-points/${id}`)
    ElMessage.success('已删除')
    await loadKnowledgePoints()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('Delete failed')
  }
}

const generateQuestions = async (row) => {
  row._generating = true
  try {
    const res = await api.post('/questions/generate', {
      knowledge_point_id: row.id,
      num_questions: 5,
      is_diagnostic: true
    })
    ElMessage.success(res.message)
    await loadQuestions()
  } catch (e) {
    ElMessage.error(e.detail || 'Generation failed. Please check AI configuration.')
  } finally {
    row._generating = false
  }
}

const viewStudentDetail = async (student) => {
  try {
    studentWeakPoints.value = await api.get(`/weak-points?student_id=${student.id}`)
    showStudentDetail.value = true
  } catch (e) {
    ElMessage.error('Failed to load student details')
    console.error(e)
  }
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}

onMounted(async () => {
  await Promise.all([loadKnowledgePoints(), loadQuestions(), loadStudents()])
})
</script>

<style scoped>
.dashboard { min-height: 100vh; }
.el-header { background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.header-content { display: flex; justify-content: space-between; align-items: center; height: 60px; }
.header-content h2 { margin: 0; font-size: 18px; }
</style>
