import { API_BASE_URL } from '../config';

const TOKEN_KEY = 'vyrox_token';
const USER_KEY = 'vyrox_user';

export const authStorage = {
  getToken: () => localStorage.getItem(TOKEN_KEY),
  setToken: (token) => localStorage.setItem(TOKEN_KEY, token),
  removeToken: () => localStorage.removeItem(TOKEN_KEY),
  getUser: () => {
    try {
      const u = localStorage.getItem(USER_KEY);
      return u ? JSON.parse(u) : null;
    } catch {
      return null;
    }
  },
  setUser: (user) => localStorage.setItem(USER_KEY, JSON.stringify(user)),
  removeUser: () => localStorage.removeItem(USER_KEY),
};

async function apiRequest(endpoint, options = {}) {
  const token = authStorage.getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const url = `${API_BASE_URL}${endpoint}`;
  const response = await fetch(url, { ...options, headers });
  
  if (response.status === 401) {
    // If token invalid, clear auth
    authStorage.removeToken();
    authStorage.removeUser();
  }

  const contentType = response.headers.get('content-type');
  if (contentType && contentType.includes('application/json')) {
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || data.message || `Request failed with status ${response.status}`);
    }
    return data;
  }

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}`);
  }

  return response;
}

export const api = {
  // Authentication
  register: async (fullName, email, password, confirmPassword) => {
    const data = await apiRequest('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
        confirm_password: confirmPassword,
      }),
    });
    authStorage.setToken(data.access_token);
    authStorage.setUser(data.user);
    return data;
  },

  login: async (email, password) => {
    const data = await apiRequest('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    authStorage.setToken(data.access_token);
    authStorage.setUser(data.user);
    return data;
  },

  getMe: async () => {
    return apiRequest('/api/auth/me');
  },

  logout: () => {
    authStorage.removeToken();
    authStorage.removeUser();
  },

  // Tasks
  createTask: (title, description, category = 'General', complexity = 1.5, autonomyMode = 'balanced') => {
    return apiRequest('/api/tasks', {
      method: 'POST',
      body: JSON.stringify({
        title,
        description,
        category,
        complexity,
        autonomy_mode: autonomyMode,
      }),
    });
  },

  listTasks: () => apiRequest('/api/tasks'),

  getTask: (taskId) => apiRequest(`/api/tasks/${taskId}`),

  // Agent Execution
  startSession: (taskId, prompt, autonomyMode = 'balanced') => {
    return apiRequest('/api/agent/start', {
      method: 'POST',
      body: JSON.stringify({
        task_id: taskId,
        prompt,
        autonomy_mode: autonomyMode,
      }),
    });
  },

  getSession: (sessionId) => apiRequest(`/api/agent/session/${sessionId}`),

  pauseSession: (sessionId) => apiRequest(`/api/agent/pause/${sessionId}`, { method: 'POST' }),

  interruptSession: (sessionId) => apiRequest(`/api/agent/interrupt/${sessionId}`, { method: 'POST' }),

  resumeSession: (sessionId) => apiRequest(`/api/agent/resume/${sessionId}`, { method: 'POST' }),

  approveStep: (sessionId, stepId, feedback = '') => {
    return apiRequest('/api/agent/step/approve', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_id: stepId,
        decision: 'approved',
        feedback,
      }),
    });
  },

  rejectStep: (sessionId, stepId, feedback = '') => {
    return apiRequest('/api/agent/step/reject', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_id: stepId,
        decision: 'rejected',
        feedback,
      }),
    });
  },

  editStep: (sessionId, stepId, title, instruction) => {
    return apiRequest('/api/agent/step/edit', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_id: stepId,
        title,
        instruction,
      }),
    });
  },

  lockStep: (sessionId, stepId, locked) => {
    return apiRequest('/api/agent/step/lock', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_id: stepId,
        locked,
      }),
    });
  },

  expandStep: (sessionId, stepId) => {
    return apiRequest('/api/agent/step/expand', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_id: stepId,
      }),
    });
  },

  reorderSteps: (sessionId, stepIds) => {
    return apiRequest('/api/agent/step/reorder', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        step_ids: stepIds,
      }),
    });
  },

  updateAutonomy: (sessionId, mode) => {
    return apiRequest('/api/agent/autonomy', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        mode,
      }),
    });
  },

  rollback: (sessionId, checkpointNum) => {
    return apiRequest(`/api/agent/rollback/${sessionId}/${checkpointNum}`, { method: 'POST' });
  },

  editArtifact: (sessionId, sectionId, content) => {
    return apiRequest('/api/agent/artifact/edit', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        section_id: sectionId,
        content,
      }),
    });
  },

  getCheckpoints: (sessionId) => apiRequest(`/api/agent/checkpoints/${sessionId}`),

  // Evaluation & Feedback
  submitFeedback: (feedbackData) => {
    return apiRequest('/api/evaluation/feedback', {
      method: 'POST',
      body: JSON.stringify(feedbackData),
    });
  },

  getAnalytics: () => apiRequest('/api/evaluation/analytics'),

  // Machine Learning
  predictAutonomy: (features) => {
    return apiRequest('/api/ml/predict', {
      method: 'POST',
      body: JSON.stringify(features),
    });
  },

  listMLModels: () => apiRequest('/api/ml/models'),

  trainMLPipeline: () => apiRequest('/api/ml/train', { method: 'POST', body: JSON.stringify({}) }),
};
