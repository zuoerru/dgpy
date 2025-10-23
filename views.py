from django.shortcuts import render

def home_view(request):
    """
    首页视图函数
    """
    context = {
        'active_tab': 'home',
        'page_title': '网络安全数据平台 - 首页',
        'page_description': '欢迎使用网络安全数据平台，集成了CISA、CVE和NVD数据',
    }
    return render(request, 'home/index.html', context)