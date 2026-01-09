const app = getApp()
const { request } = require('../../utils/request.js')

Page({
    data: {
        resume: {
            name: '',
            phone: '',
            email: '',
            education: '',
            awards: '',
            projects: '',
            skills: ''
        },
        loading: false,
        errors: {}
    },

    onLoad() {
        // 加载草稿
        this.loadDraft()
    },

    onUnload() {
        // 离开页面时自动保存草稿
        this.saveDraft()
    },

    loadDraft() {
        const draft = wx.getStorageSync('resumeDraft')
        if (draft) {
            this.setData({ resume: draft })
            wx.showToast({ title: '已加载草稿', icon: 'none', duration: 1500 })
        }
    },

    saveDraft() {
        const r = this.data.resume
        // 只有有内容时才保存
        if (r.name || r.phone || r.email || r.education || r.projects || r.skills) {
            wx.setStorageSync('resumeDraft', r)
        }
    },

    inputChange(e) {
        const key = e.currentTarget.dataset.key
        const value = e.detail.value
        this.setData({
            [`resume.${key}`]: value,
            [`errors.${key}`]: '' // 清除该字段的错误
        })

        // 延迟自动保存
        if (this._saveTimer) clearTimeout(this._saveTimer)
        this._saveTimer = setTimeout(() => {
            this.saveDraft()
        }, 2000)
    },

    validateForm() {
        const r = this.data.resume
        const errors = {}

        // 姓名验证
        if (!r.name.trim()) {
            errors.name = '请输入姓名'
        }

        // 电话验证
        if (!r.phone.trim()) {
            errors.phone = '请输入联系电话'
        } else if (!/^1[3-9]\d{9}$/.test(r.phone.trim())) {
            errors.phone = '请输入正确的手机号码'
        }

        // 邮箱验证（可选但格式需正确）
        if (r.email.trim() && !/^[\w-]+(\.[\w-]+)*@[\w-]+(\.[\w-]+)+$/.test(r.email.trim())) {
            errors.email = '请输入正确的邮箱格式'
        }

        this.setData({ errors })

        // 如果有错误，显示第一个错误
        const firstError = Object.values(errors)[0]
        if (firstError) {
            wx.showToast({ title: firstError, icon: 'none' })
            return false
        }

        return true
    },

    generateResume() {
        // 表单验证
        if (!this.validateForm()) {
            return
        }

        const r = this.data.resume

        this.setData({ loading: true })
        request({
            url: '/resume',
            method: 'POST',
            data: r
        }).then(res => {
            const downloadUrl = res.url

            // 清除草稿
            wx.removeStorageSync('resumeDraft')

            // 记录到历史
            this.addToHistory('resume', `生成简历: ${r.name}`)

            wx.showModal({
                title: '简历生成成功',
                content: res.msg ? `${res.msg}\n\n点击确定复制下载链接` : '点击确定复制下载链接',
                confirmText: '复制链接',
                cancelText: '关闭',
                success: (modalRes) => {
                    if (modalRes.confirm) {
                        wx.setClipboardData({
                            data: downloadUrl,
                            success: () => {
                                wx.showToast({ title: '链接已复制' })
                            }
                        })
                    }
                }
            })
        }).catch(err => {
            console.error('Generate resume failed', err)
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
        if (history.length > 20) {
            history.pop()
        }
        wx.setStorageSync('practiceHistory', history)
    },

    clearDraft() {
        wx.showModal({
            title: '确认清空',
            content: '确定要清空当前填写的内容吗？',
            success: (res) => {
                if (res.confirm) {
                    wx.removeStorageSync('resumeDraft')
                    this.setData({
                        resume: {
                            name: '',
                            phone: '',
                            email: '',
                            education: '',
                            awards: '',
                            projects: '',
                            skills: ''
                        },
                        errors: {}
                    })
                    wx.showToast({ title: '已清空', icon: 'success' })
                }
            }
        })
    }
})
