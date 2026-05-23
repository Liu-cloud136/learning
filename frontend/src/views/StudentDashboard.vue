<template>
  <div class="dashboard">
    <el-container>
      <el-header>
        <div class="header-content">
          <h2>学生端 - 个性化学习系统</h2>
          <div>
            <span>{{ user?.name }}</span>
            <el-button type="danger" size="small" @click="logout" style="margin-left:10px">退出</el-button>
          </div>
        </div>
      </el-header>

      <el-main>
        <div v-if="!diagnosticDone" class="diagnostic-prompt">
          <el-card>
            <h3>欢迎！请先完成摸底考试</h3>
            <p>系统将通过10道题快速定位你的知识薄弱点，以便为你制定个性化学习计划。</p>
            <el-button type="primary" size="large" @click="startDiagnostic" :loading="loading">
              开始摸底考试
            </el-button>
          </el-card>
        </div>

        <div v-else>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card>
                <template #header>考试成绩</template>
                <div class="stat-number">{{ diagnosticResult?.score?.toFixed(1) }}分</div>
                <p>正确: {{ diagnosticResult?.correct_count }} / {{ diagnosticResult?.total_questions }}</p>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>考试次数</template>
                <div class="stat-number">{{ examHistory.length }}</div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card>
                <template #header>薄弱知识点</template>
                <div class="stat-number">{{ weakPoints.length }}</div>
              </el-card>
            </el-col>
          </el-row>

          <el-card style="margin-top:20px">
            <template #header>薄弱知识点详情</template>
            <el-table :data="weakPoints" stripe>
              <el-table-column prop="knowledge_point_title" label="知识点" />
              <el-table-column prop="error_count" label="错误次数" width="100" />
              <el-table-column prop="attempt_count" label="尝试次数" width="100" />
              <el-table-column label="掌握程度" width="200">
                <template #default="{ row }">
                  <el-progress :percentage="Math.round(row.mastery_level * 100)" :color="getColor(row.mastery_level)" />
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="weakPoints.length === 0" description="暂无薄弱知识点，继续保持！" />
          </el-card>

          <el-card style="margin-top:20px">
            <template #header>考试历史</template>
            <el-table :data="examHistory" stripe>
              <el-table-column prop="exam_type" label="考试类型">
                <template #default="{ row }">
                  {{ row.exam_type === 'diagnostic' ? '摸底考试' : '练习考试' }}
                </template>
              </el-table-column>
              <el-table-column prop="score" label="分数">
                <template #default="{ row }">{{ row.score?.toFixed(1) }}分</template>
              </el-table-column>
              <el-table-column prop="correct_count" label="正确/总数">
                <template #default="{ row }">{{ row.correct_count }}/{{ row.total_questions }}</template>
              </el-table-column>
              <el-table-column prop="started_at" label="时间" />
            </el-table>
          </el-card>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
const loading = ref(false)
const diagnosticDone = ref(false)
const diagnosticResult = ref(null)
const weakPoints = ref([])
const examHistory = ref([])

const getColor = (level) => {
  if (level < 0.3) return '#f56c6c'
  if (level < 0.6) return '#e6a23c'
  return '#67c23a'
}

const checkDiagnostic = async () => {
  try {
    const res = await api.get('/exams/diagnostic-status')
    diagnosticDone.value = res.completed
    if (res.exam) diagnosticResult.value = res.exam
  } catch (e) {
    console.error(e)
  }
}

const loadWeakPoints = async () => {
  try {
    weakPoints.value = await api.get('/weak-points')
  } catch (e) {
    console.error(e)
  }
}

const loadExamHistory = async () => {
  try {
    examHistory.value = await api.get('/exams/history')
  } catch (e) {
    console.error(e)
  }
}

const startDiagnostic = () => {
  router.push('/student/exam')
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}

onMounted(async () => {
  await checkDiagnostic()
  if (diagnosticDone.value) {
    await Promise.all([loadWeakPoints(), loadExamHistory()])
  }
})
</script>

<style scoped>
.dashboard { min-height: 100vh; }
.el-header { background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.header-content { display: flex; justify-content: space-between; align-items: center; height: 60px; }
.header-content h2 { margin: 0; font-size: 18px; }
.diagnostic-prompt { text-align: center; padding: 60px 0; }
.diagnostic-prompt h3 { font-size: 24px; margin-bottom: 15px; }
.diagnostic-prompt p { color: #666; margin-bottom: 30px; }
.stat-number { font-size: 36px; font-weight: bold; color: #409eff; text-align: center; }
</style>
