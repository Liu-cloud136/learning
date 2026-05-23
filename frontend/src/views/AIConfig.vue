<template>
  <div class="ai-config-page">
    <el-container>
      <el-header>
        <div class="header-content">
          <h2>AI Configuration - Admin Panel</h2>
          <div>
            <el-button @click="$router.push('/teacher')" size="small">教师端</el-button>
            <el-button type="danger" size="small" @click="logout" style="margin-left:10px">退出</el-button>
          </div>
        </div>
      </el-header>

      <el-main>
        <el-card class="config-card">
          <template #header>
            <h3>AI Service Configuration</h3>
            <p class="subtitle">Configure your AI provider for automatic question generation. Compatible with OpenAI-compatible APIs (SiliconFlow, OpenAI, DeepSeek, etc.)</p>
          </template>

          <el-form :model="config" label-width="140px" label-position="top">
            <el-form-item label="Provider Name">
              <el-select v-model="config.provider_name" style="width:100%" filterable allow-create>
                <el-option label="SiliconFlow (硅基流动)" value="siliconflow" />
                <el-option label="OpenAI" value="openai" />
                <el-option label="DeepSeek" value="deepseek" />
                <el-option label="Moonshot (月之暗面)" value="moonshot" />
                <el-option label="Zhipu AI (智谱)" value="zhipu" />
                <el-option label="Custom" value="custom" />
              </el-select>
            </el-form-item>

            <el-form-item label="API Base URL">
              <el-input v-model="config.api_base_url" placeholder="https://api.siliconflow.cn/v1">
                <template #prepend>URL</template>
              </el-input>
              <div class="url-hints">
                <el-tag size="small" @click="config.api_base_url = 'https://api.siliconflow.cn/v1'" style="cursor:pointer">SiliconFlow</el-tag>
                <el-tag size="small" @click="config.api_base_url = 'https://api.openai.com/v1'" style="cursor:pointer">OpenAI</el-tag>
                <el-tag size="small" @click="config.api_base_url = 'https://api.deepseek.com/v1'" style="cursor:pointer">DeepSeek</el-tag>
                <el-tag size="small" @click="config.api_base_url = 'https://api.moonshot.cn/v1'" style="cursor:pointer">Moonshot</el-tag>
              </div>
            </el-form-item>

            <el-form-item label="API Key">
              <el-input v-model="config.api_key" placeholder="sk-xxxxxxxxxxxxxxxx" show-password type="password">
                <template #append>
                  <el-button @click="fetchModels" :loading="fetchingModels">Fetch Models</el-button>
                </template>
              </el-input>
            </el-form-item>

            <el-form-item label="Select Model">
              <el-select v-model="config.selected_model" style="width:100%" filterable :loading="fetchingModels" placeholder="First fetch models list">
                <el-option v-for="m in models" :key="m" :label="m" :value="m" />
              </el-select>
              <p v-if="models.length > 0" class="model-count">Found {{ models.length }} models</p>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveConfig" :loading="saving" size="large">
                Save Configuration
              </el-button>
              <el-button @click="testConnection" :loading="testing" size="large">
                Test Connection
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card style="margin-top:20px">
          <template #header>Usage Instructions</template>
          <div class="instructions">
            <h4>Configuration Steps:</h4>
            <ol>
              <li>Select your AI provider or enter a custom provider name</li>
              <li>Enter the API Base URL (must be OpenAI-compatible endpoint)</li>
              <li>Enter your API Key</li>
              <li>Click "Fetch Models" to automatically load available models</li>
              <li>Select a model from the list</li>
              <li>Save the configuration</li>
            </ol>
            <h4>Supported Providers:</h4>
            <ul>
              <li><strong>SiliconFlow (硅基流动)</strong>: https://api.siliconflow.cn/v1</li>
              <li><strong>OpenAI</strong>: https://api.openai.com/v1</li>
              <li><strong>DeepSeek</strong>: https://api.deepseek.com/v1</li>
              <li><strong>Moonshot (月之暗面)</strong>: https://api.moonshot.cn/v1</li>
              <li>Any OpenAI-compatible API endpoint</li>
            </ul>
          </div>
        </el-card>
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
const saving = ref(false)
const testing = ref(false)
const fetchingModels = ref(false)
const models = ref([])

const config = ref({
  provider_name: 'siliconflow',
  api_base_url: 'https://api.siliconflow.cn/v1',
  api_key: '',
  selected_model: ''
})

const loadConfig = async () => {
  try {
    const res = await api.get('/ai-config')
    if (res) {
      config.value.provider_name = res.provider_name || 'siliconflow'
      config.value.api_base_url = res.api_base_url || ''
      config.value.api_key = res.api_key_full || ''
      config.value.selected_model = res.selected_model || ''
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchModels = async () => {
  if (!config.value.api_base_url || !config.value.api_key) {
    ElMessage.warning('Please enter API URL and Key first')
    return
  }
  fetchingModels.value = true
  try {
    const res = await api.post('/ai-config/fetch-models', {
      provider_name: config.value.provider_name,
      api_base_url: config.value.api_base_url,
      api_key: config.value.api_key
    })
    models.value = res.models
    ElMessage.success(`Fetched ${res.models.length} models`)
  } catch (e) {
    ElMessage.error(e.detail || 'Failed to fetch models')
  } finally {
    fetchingModels.value = false
  }
}

const saveConfig = async () => {
  if (!config.value.api_base_url || !config.value.api_key) {
    ElMessage.warning('Please fill in all required fields')
    return
  }
  saving.value = true
  try {
    await api.post('/ai-config', config.value)
    ElMessage.success('Configuration saved successfully!')
  } catch (e) {
    ElMessage.error(e.detail || 'Save failed')
  } finally {
    saving.value = false
  }
}

const testConnection = async () => {
  testing.value = true
  try {
    const res = await api.post('/ai-config/fetch-models', {
      provider_name: config.value.provider_name,
      api_base_url: config.value.api_base_url,
      api_key: config.value.api_key
    })
    ElMessage.success(`Connection successful! Found ${res.models.length} models.`)
  } catch (e) {
    ElMessage.error('Connection failed: ' + (e.detail || 'Check your URL and API Key'))
  } finally {
    testing.value = false
  }
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}

onMounted(loadConfig)
</script>

<style scoped>
.ai-config-page { min-height: 100vh; }
.el-header { background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.header-content { display: flex; justify-content: space-between; align-items: center; height: 60px; }
.header-content h2 { margin: 0; font-size: 18px; }
.config-card { max-width: 800px; }
.subtitle { color: #666; font-size: 14px; margin-top: 5px; }
.url-hints { margin-top: 8px; display: flex; gap: 8px; flex-wrap: wrap; }
.model-count { color: #67c23a; font-size: 12px; margin-top: 5px; }
.instructions { line-height: 1.8; }
.instructions h4 { margin: 15px 0 10px; }
</style>
