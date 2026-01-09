const app = getApp()
const { request } = require('../../utils/request.js')

Page({
    data: {
        currentJob: '未选岗位',
        skills: [],
        loading: false,
        history: [] // 练习历史记录
    },

    onLoad() {
        // 加载历史记录
        this.loadHistory()
    },

    onShow() {
        // 每次进入页面刷新岗位
        const job = app.globalData.currentJob
        if (job !== this.data.currentJob) {
            this.setData({ currentJob: job })
            if (job !== '未选岗位' && job !== '选择岗位') {
                this.fetchSkills()
            }
        }
    },

    loadHistory() {
        const history = wx.getStorageSync('practiceHistory') || []
        this.setData({ history: history.slice(0, 5) }) // 只显示最近5条
    },

    fetchSkills() {
        if (this.data.loading) return

        this.setData({ loading: true })
        // 使用 unified request，禁用默认 loading 以展示骨架屏
        request({
            url: '/skills',
            data: { job: this.data.currentJob },
            loading: false
        }).then(res => {
            this.setData({ skills: res.data })
            // 记录到历史
            this.addToHistory('skills', this.data.currentJob)
        }).catch(err => {
            // 错误已统一提示，如有特殊处理写在这里
            console.error('Fetch skills failed', err)
        }).finally(() => {
            this.setData({ loading: false })
        })
    },

    addToHistory(type, content) {
        const history = wx.getStorageSync('practiceHistory') || []
        const record = {
            id: Date.now(),
            type: type,
            content: content,
            time: new Date().toLocaleString('zh-CN')
        }
        history.unshift(record)
        // 最多保存20条
        if (history.length > 20) {
            history.pop()
        }
        wx.setStorageSync('practiceHistory', history)
        this.setData({ history: history.slice(0, 5) })
    },

    goToInterview() {
        // 记录开始面试
        try {
            if (this.data.currentJob && this.data.currentJob !== '未选岗位') {
                this.addToHistory('interview', `开始${this.data.currentJob}面试练习`)
            }
        } catch (e) {
            console.error('Add history failed:', e)
        }

        wx.switchTab({
            url: '/pages/interview/interview',
            fail: (err) => {
                console.error('Nav failed:', err)
                wx.showToast({ title: '无法跳转，请重试', icon: 'none' })
            }
        })
    },

    goToResume() {
        wx.switchTab({
            url: '/pages/resume/resume',
            fail: (err) => {
                console.error('Nav failed:', err)
                wx.showToast({ title: '无法跳转，请重试', icon: 'none' })
            }
        })
    },

    goToHistory() {
        const history = wx.getStorageSync('practiceHistory') || []
        if (history.length === 0) {
            wx.showToast({ title: '暂无历史记录', icon: 'none' })
            return
        }

        // 显示历史记录列表
        const items = history.slice(0, 10).map(item => {
            const typeMap = {
                'skills': '📚 技能查询',
                'interview': '💬 面试练习',
                'resume': '📝 简历生成'
            }
            return `${typeMap[item.type] || '📌 其他'}: ${item.content}`
        })

        wx.showActionSheet({
            itemList: items,
            success: () => { },
            fail: () => { }
        })
    },

    clearHistory() {
        wx.showModal({
            title: '确认清空',
            content: '确定要清空所有历史记录吗？',
            success: (res) => {
                if (res.confirm) {
                    wx.removeStorageSync('practiceHistory')
                    this.setData({ history: [] })
                    wx.showToast({ title: '已清空', icon: 'success' })
                }
            }
        })
    }
})
