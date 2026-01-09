App({
  onLaunch() {
    // 展示本地存储能力
    const logs = wx.getStorageSync('logs') || []
    logs.unshift(Date.now())
    wx.setStorageSync('logs', logs)

    // 恢复用户选择的岗位
    const profile = wx.getStorageSync('userProfile')
    if (profile && profile.jobName) {
      this.globalData.currentJob = profile.jobName
    }
  },

  globalData: {
    userInfo: null,
    // 后端地址配置
    // 开发环境使用 localhost，生产环境需要替换为真实服务器地址
    baseUrl: 'http://localhost:8000/api',
    currentJob: '选择岗位'
  }
})
