<template>
  <div class="exam-container">
    <el-card v-if="!submitted">
      <template #header>
        <div class="exam-header">
          <h2>摸底考试</h2>
          <span>{{ currentIndex + 1 }} / {{ questions.length }}</span>
        </div>
      </template>

      <div v-if="questions.length === 0 && !loading" class="no-questions">
        <el-empty description="暂无题目，请联系教师生成题目">
          <el-button @click="$router.push('/student')">返回</el-button>
        </el-empty>
      </div>

      <div v-else-if="loading" style="text-align:center;padding:40px">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>正在加载题目...</p>
      </div>

      <div v-else class="question-area">
        <div class="question-text">
          <span class="q-number">{{ currentIndex + 1 }}.</span>
          {{ currentQuestion?.question_text }}
        </div>

        <el-radio-group v-model="answers[currentQuestion?.id]" class="options">
          <el-radio
            v-for="option in currentQuestion?.options"
            :key="option"
            :label="option.charAt(0)"
            class="option-item"
          >
            {{ option }}
          </el-radio>
        </el-radio-group>

        <div class="nav-buttons">
          <el-button @click="prevQuestion" :disabled="currentIndex === 0">上一题</el-button>
          <el-button v-if="currentIndex < questions.length - 1" type="primary" @click="nextQuestion">下一题</el-button>
          <el-button v-else type="success" @click="submitExam" :loading="submitting">提交考试</el-button>
        </div>

        <div class="question-dots">
          <span
            v-for="(q, i) in questions"
            :key="q.id"
            :class="['dot', { active: i === currentIndex, answered: answers[q.id] }]"
            @click="currentIndex = i"
          />
        </div>
      </div>
    </el-card>

    <el-card v-else class="result-card">
      <h2>考试结果</h2>
      <div class="score">{{ result?.score?.toFixed(1) }}分</div>
      <p>正确: {{ result?.correct_count }} / {{ result?.total_questions }} 题</p>
      <el-button type="primary" @click="$router.push('/student')">返回学习中心</el-button>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../utils/api'

const loading = ref(true)
const submitting = ref(false)
const submitted = ref(false)
const questions = ref([])
const currentIndex = ref(0)
const answers = ref({})
const examId = ref(null)
const result = ref(null)

const currentQuestion = computed(() => questions.value[currentIndex.value])

const prevQuestion = () => { if (currentIndex.value > 0) currentIndex.value-- }
const nextQuestion = () => { if (currentIndex.value < questions.value.length - 1) currentIndex.value++ }

const startExam = async () => {
  loading.value = true
  try {
    const res = await api.post('/exams/diagnostic')
    examId.value = res.exam_id
    questions.value = res.questions
  } catch (e) {
    ElMessage.error(e.detail || 'Failed to start exam')
  } finally {
    loading.value = false
  }
}

const submitExam = async () => {
  const unanswered = questions.value.filter(q => !answers.value[q.id]).length
  if (unanswered > 0) {
    try {
      await ElMessageBox.confirm(`还有 ${unanswered} 题未作答，确定提交吗？`, '提示', { type: 'warning' })
    } catch { return }
  }

  submitting.value = true
  try {
    result.value = await api.post('/exams/submit', {
      exam_id: examId.value,
      answers: answers.value
    })
    submitted.value = true
  } catch (e) {
    ElMessage.error(e.detail || 'Submit failed')
  } finally {
    submitting.value = false
  }
}

onMounted(startExam)
</script>

<style scoped>
.exam-container { max-width: 800px; margin: 40px auto; padding: 0 20px; }
.exam-header { display: flex; justify-content: space-between; align-items: center; }
.exam-header h2 { margin: 0; }
.question-area { padding: 20px 0; }
.question-text { font-size: 18px; line-height: 1.6; margin-bottom: 24px; }
.q-number { color: #409eff; font-weight: bold; }
.options { display: flex; flex-direction: column; gap: 12px; }
.option-item { display: flex; align-items: center; padding: 12px 16px; border: 1px solid #e4e7ed; border-radius: 8px; margin: 0; height: auto; }
.option-item:hover { border-color: #409eff; background: #f0f7ff; }
.nav-buttons { margin-top: 30px; display: flex; justify-content: center; gap: 15px; }
.question-dots { display: flex; justify-content: center; gap: 8px; margin-top: 20px; flex-wrap: wrap; }
.dot { width: 12px; height: 12px; border-radius: 50%; background: #ddd; cursor: pointer; transition: all 0.2s; }
.dot.active { background: #409eff; transform: scale(1.3); }
.dot.answered { background: #67c23a; }
.result-card { text-align: center; max-width: 500px; margin: 80px auto; }
.score { font-size: 60px; font-weight: bold; color: #409eff; margin: 20px 0; }
.no-questions { padding: 40px 0; }
</style>
