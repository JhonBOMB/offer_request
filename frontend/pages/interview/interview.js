const app = getApp()
const { request } = require('../../utils/request.js')

Page({
    data: {
        currentJob: '',
        questions: [],
        currentIndex: 0,
        showAnswer: false,
        loading: false
    },

    onShow() {
        const job = app.globalData.currentJob
        if (job !== this.data.currentJob) {
            this.setData({
                currentJob: job,
                currentIndex: 0,
                showAnswer: false
            })
            if (job && job !== '选择岗位' && job !== '未选岗位') {
                this.fetchQuestions()
            }
        }
    },

    fetchQuestions() {
        this.setData({ loading: true })
        request({
            url: '/interview',
            data: { job: this.data.currentJob },
            loading: false
        }).then(res => {
            this.setData({ questions: res.data })
        }).catch(err => {
            console.error('Fetch questions failed', err)
        }).finally(() => {
            this.setData({ loading: false })
        })
    },

    toggleAnswer() {
        this.setData({ showAnswer: !this.data.showAnswer })
    },

    prevQuestion() {
        if (this.data.currentIndex > 0) {
            this.setData({
                currentIndex: this.data.currentIndex - 1,
                showAnswer: false
            })
        }
    },

    nextQuestion() {
        if (this.data.currentIndex < this.data.questions.length - 1) {
            this.setData({
                currentIndex: this.data.currentIndex + 1,
                showAnswer: false
            })
        }
    },

    goToMine() {
        wx.switchTab({
            url: '/pages/mine/mine'
        })
    }
})
