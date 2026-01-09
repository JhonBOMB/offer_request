const app = getApp()

/**
 * 统一网络请求封装
 * @param {Object} options 请求配置
 * @param {string} options.url 接口地址 (不带 BaseURL)
 * @param {string} options.method 请求方法 GET/POST
 * @param {Object} options.data 请求数据
 * @param {boolean} options.loading 是否显示 loading
 * @param {number} options.retry 重试次数，默认 1
 */
const request = (options) => {
    return new Promise((resolve, reject) => {
        // 获取全局 BaseURL
        // 注意：这里假设 app.globalData 在调用时已经准备好
        // 如果是 app.js onLaunch 中调用，可能需要注意时序，但在页面中调用没问题
        const app = getApp()
        const baseUrl = app.globalData.baseUrl || 'http://localhost:8000/api'

        // 拼接完整 URL
        const url = `${baseUrl}${options.url.startsWith('/') ? '' : '/'}${options.url}`

        // 显示 Loading
        if (options.loading !== false) {
            wx.showLoading({ title: '加载中...', mask: true })
        }

        const doRequest = (remainingRetries) => {
            wx.request({
                url: url,
                method: options.method || 'GET',
                data: options.data || {},
                header: {
                    'content-type': 'application/json',
                    ...options.header
                },
                success: (res) => {
                    if (res.statusCode >= 200 && res.statusCode < 300) {
                        // 业务状态码判断
                        if (res.data.code === 0) {
                            resolve(res.data)
                        } else {
                            // 业务错误
                            wx.showToast({ title: res.data.msg || '请求失败', icon: 'none' })
                            reject(res.data)
                        }
                    } else {
                        // HTTP 错误
                        handleFail(remainingRetries, `HTTP Error ${res.statusCode}`)
                    }
                },
                fail: (err) => {
                    handleFail(remainingRetries, err.errMsg || '网络请求失败')
                },
                complete: () => {
                    if (options.loading !== false) {
                        wx.hideLoading()
                    }
                }
            })
        }

        const handleFail = (remainingRetries, errMsg) => {
            if (remainingRetries > 0) {
                console.log(`Resources loading failed, retrying... (${remainingRetries} left)`)
                // 延迟 500ms 重试
                setTimeout(() => {
                    doRequest(remainingRetries - 1)
                }, 500)
            } else {
                wx.showToast({ title: '网络繁忙，请稍后', icon: 'none' })
                reject({ msg: errMsg })
            }
        }

        // 开始请求，默认重试 1 次
        doRequest(options.retry === undefined ? 1 : options.retry)
    })
}

module.exports = {
    request
}
