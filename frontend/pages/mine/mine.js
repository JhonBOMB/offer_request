const app = getApp()
const { request } = require('../../utils/request.js')

Page({
    data: {
        userInfo: {},
        major: '',
        jobs: ['Java开发', '前端开发', 'Python开发', 'UI设计', '产品经理'],
        jobIndex: 0,
        loading: false
    },

    onLoad() {
        // 读取本地存储
        const profile = wx.getStorageSync('userProfile') || {}
        this.setData({
            major: profile.major || '',
            jobIndex: profile.jobIndex || 0
        })

        // 同步全局岗位
        if (profile.jobName) {
            app.globalData.currentJob = profile.jobName
        }

        // 获取岗位列表（从后端）
        this.fetchJobs()
    },

    fetchJobs() {
        this.setData({ loading: true })
        request({
            url: '/jobs',
            loading: false
        }).then(res => {
            this.setData({ jobs: res.data })
            // 如果有保存的岗位索引，重新同步
            const profile = wx.getStorageSync('userProfile') || {}
            if (profile.jobIndex !== undefined && profile.jobIndex < res.data.length) {
                app.globalData.currentJob = res.data[profile.jobIndex]
            }
        }).catch(err => {
            console.error('Fetch jobs failed', err)
        }).finally(() => {
            this.setData({ loading: false })
        })
    },

    onMajorInput(e) {
        this.setData({ major: e.detail.value })
    },

    onJobChange(e) {
        const index = e.detail.value
        this.setData({ jobIndex: index })
        // 同步到全局
        app.globalData.currentJob = this.data.jobs[index]
    },

    saveProfile() {
        const profile = {
            major: this.data.major,
            jobIndex: this.data.jobIndex,
            jobName: this.data.jobs[this.data.jobIndex]
        }
        wx.setStorageSync('userProfile', profile)
        wx.showToast({
            title: '信息已保存',
            icon: 'success'
        })
        // 强制同步全局岗位
        app.globalData.currentJob = profile.jobName
    },

    resetProfile() {
        wx.showModal({
            title: '确认重置',
            content: '确定要清空所有个人信息吗？',
            success: (res) => {
                if (res.confirm) {
                    // 清空本地存储
                    wx.removeStorageSync('userProfile')
                    // 重置页面数据
                    this.setData({
                        major: '',
                        jobIndex: 0
                    })
                    // 重置全局岗位
                    app.globalData.currentJob = '选择岗位'
                    wx.showToast({
                        title: '已重置',
                        icon: 'success'
                    })
                }
            }
        })
    }
})
