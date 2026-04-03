# coding:utf-8

import base64
import json
import math
import os
import random
import sys
import time

import ddddocr
import requests
import undetected_chromedriver as uc
from PIL import Image
from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.tool_utils import ToolBox
from utils.log import log


class WebDriverFactory:
    def __init__(self, browser_type: str, platform_info: str, path: str = None, address: str = None, headless: bool = False, version: int = 109):
        """
        初始化WebDriverFactory对象

        :param browser_type: 浏览器名称，支持"chrome"和"selenium"
        :param platform_info: 平台名称
        :param path: 浏览器驱动程序路径，仅在browser为"chrome"时需要
        :param address: 调试地址，仅在browser为"chrome"时需要
        :param headless: 是否启用无头模式，仅在browser为"selenium"时需要
        :param version: 浏览器版本，仅在browser为"selenium"时需要
        """
        self.browser_type = browser_type
        self.headless = headless
        self.version = version
        self.driver_path = path
        self.debugger_address = address
        self.platform_info = platform_info

    def attach_to_browser(self, driver_path: str, debugger_address: str) -> webdriver.Chrome:
        """
        连接到已经打开的浏览器

        :param driver_path: 浏览器驱动程序路径
        :param debugger_address: 调试地址
        :return: webdriver.Chrome对象
        """
        options = webdriver.ChromeOptions()
        options.debugger_address = debugger_address
        driver = webdriver.Chrome(executable_path=driver_path, options=options)
        return driver

    def get_driver(self) -> webdriver.Chrome:
        """
        获取浏览器驱动程序对象

        :return: webdriver.Chrome对象
        """
        if self.browser_type == "chrome":
            driver = self.attach_to_browser(
                self.driver_path, self.debugger_address)
        elif self.browser_type == "selenium":
            if self.platform_info == "linux":
                chrome_options = Options()
                # “–no-sandbox”参数是让Chrome在root权限下跑
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                # “–headless”参数是不用打开图形界面
                chrome_options.add_argument('--headless')
                chrome_options.add_argument(
                    'blink-settings=imagesEnabled=false')
                chrome_options.add_argument('--disable-gpu')
                chrome_options.add_argument(
                    '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36')

                # 使用 Chromium 的 WebDriver
                driver_path = "/usr/local/bin/chromedriver"
                driver = uc.Chrome(
                    driver_executable_path=driver_path, options=chrome_options, version_main=103)

                # options = uc.ChromeOptions()
                # options.version_main = 103
                # options.add_argument('--no-sandbox')
                # options.add_argument('--disable-dev-shm-usage')
                # options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36')
                # driver = uc.Chrome(driver_executable_path="/usr/local/bin/chromedriver", options=options)
                driver.execute_script(
                    "Object.defineProperty(navigator, 'platform', {get: function() {return 'Win32';}})")
                log.info(f"driver: {driver}")
            else:
                driver = uc.Chrome(driver_executable_path=self.driver_path,
                                   headless=self.headless, version_main=self.version)
        else:
            raise Exception("Invalid browser name")
        return driver


class LiepinHrLogin:
    def __init__(self, driver, username, password):
        # 拖拽三次更换图片及背景图
        # self.username = "szinvt1"
        # self.password = "invt0106926!"
        self.username = username
        self.password = password
        self.user_pass_err_tag = "用户名或密码错误"
        self.too_many_opt_tag = "操作次数过多"

        self.login_title_tag = "首页"
        self.login_url = 'https://h.liepin.com/account/login'
        self.select_pass_xpath = '//*[@id="main-container"]//ul[@class="login-tab"]/li[2]'

        self.user_input_xpath = '//*[@class="user-item"]//input'
        self.pass_input_xpath = '//*[@class="pass-item"]//input'
        self.login_bt_xpath = '//*[@class="quick-login-btn-wrap"]/button/span'

        self.bg_xpath = '//*[@id="slideBgWrap"]//img'
        self.move_bk_xpath = '//*[@id="slideBlockWrap"]//img'
        self.drag_button_id = "tcaptcha_drag_button"
        self.drag_flush_btn = '//*[@id="reload"]'

        self.tip_btn = '//*[@class="ant-modal-confirm-btns"]//button'
        self.tcaptcha_iframe = "tcaptcha_iframe"
        self.driver = driver
        self.slider_left_distance = 36
        self.login_tag = 0  # -1 0 1: 失败,登录,成功

    def image_recognition(self):
        if ToolBox.is_element_loaded(self.driver, self.bg_xpath):
            bg_src = self.driver.find_element(
                By.XPATH, self.bg_xpath).get_attribute("src")
            bk_src = self.driver.find_element(
                By.XPATH, self.move_bk_xpath).get_attribute("src")
            log.info(f"bg src: {bg_src}\nbk src: {bk_src}")

            det = ddddocr.DdddOcr(det=False, ocr=False, show_ad=False)
            background_bytes = requests.get(bg_src).content
            time.sleep(2)
            target_bytes = requests.get(bk_src).content
            log.info(f"{len(background_bytes)}__{len(target_bytes)}")
            res = det.slide_match(
                target_bytes, background_bytes, simple_target=True)
            bg_left_px = res.get("target")[0]
            margin_px = math.ceil(10/(341/680))
            log.info(f"res: {res}")
            # log.info(f"bg_left_px: {bg_left_px}")
            # log.info(f"margin_px: {margin_px}")
            log.info(self.slider_left_distance)
            diff_px = (bg_left_px+margin_px)*(341/680) - \
                self.slider_left_distance
            log.info(f"diff_px: {diff_px}")
            tracks = ToolBox.calculate_distance(diff_px)
            return tracks

    def drag_slider(self, driver, tracks):
        if ToolBox.is_element_loaded(driver, self.drag_button_id):
            dragger = self.driver.find_element(By.ID, self.drag_button_id)
            action = ActionChains(self.driver)
            action.click_and_hold(dragger).perform()  # 按住不松
            ToolBox.random_sleep()
            for num in tracks['num_list'][0:10]:  # 右滑
                action.move_by_offset(xoffset=num, yoffset=0)
            action.perform()  # 执行滑动
            time.sleep(0.05)

            dragger = self.driver.find_element(
                By.ID, self.drag_button_id)  # 再次定位按钮
            action = ActionChains(self.driver)
            action.click_and_hold(dragger).perform()
            for num in tracks['num_list'][10:40]:  # 右滑
                action.move_by_offset(xoffset=num, yoffset=0)
            action.perform()  # 执行滑动
            time.sleep(0.04)

            dragger = self.driver.find_element(
                By.ID, self.drag_button_id)  # 再次定位按钮
            action = ActionChains(self.driver)
            action.click_and_hold(dragger).perform()
            for num in tracks['num_list'][40:]:  # 右滑
                action.move_by_offset(xoffset=num, yoffset=0)
            action.perform()  # 执行滑动
            time.sleep(0.07)

            dragger = self.driver.find_element(
                By.ID, self.drag_button_id)  # 再次定位按钮
            action = ActionChains(self.driver)
            action.click_and_hold(dragger).perform()  # 按住
            for back_track in tracks['back_tracks'][0:10]:  # 左滑
                action.move_by_offset(xoffset=back_track, yoffset=0)
            action.perform()  # 执行滑动
            time.sleep(0.04)

            dragger = self.driver.find_element(
                By.ID, self.drag_button_id)  # 再次定位按钮
            action = ActionChains(self.driver)
            action.click_and_hold(dragger).perform()  # 按住
            for back_track in tracks['back_tracks'][10:]:  # 左滑
                action.move_by_offset(xoffset=back_track, yoffset=0)
            action.release().perform()  # 松开鼠标 执行滑动
            time.sleep(3)

    def input_user_pass(self):
        # 选择密码登录
        ToolBox.click_button(self.driver, self.select_pass_xpath)
        log.info("1. 点击密码登录选项")

        # 用户名输入
        ToolBox.input_text(self.driver, self.user_input_xpath, self.username)
        log.info("2. 用户文本输入")

        # 密码输入
        ToolBox.input_text(self.driver, self.pass_input_xpath, self.password)
        log.info("3. 密码文本输入")

        # 点击登录
        ToolBox.click_button(self.driver, self.login_bt_xpath)
        log.info("4. 点击登陆按钮")
        time.sleep(10)

    def captcha_opt(self):
        # driver定位iframe
        if ToolBox.is_element_loaded(self.driver, self.tcaptcha_iframe):
            self.driver.switch_to.frame('tcaptcha_iframe')

        # 获取滑动值数组
        tracks = self.image_recognition()

        # 拖动滑块
        self.drag_slider(self.driver, tracks)

        # driver退出iframe
        self.driver.switch_to.default_content()
        time.sleep(2)

        log.info(f"登录后 driver title: {self.driver.title}")
        log.info(f"登录后 url: {self.driver.current_url}")

        if self.login_title_tag == self.driver.title:
            self.login_tag = 1
        elif ToolBox.is_element_loaded(self.driver, self.tcaptcha_iframe):
            # 点击刷新按钮更换滑块
            self.driver.switch_to.frame('tcaptcha_iframe')
            ToolBox.click_button(self.driver, self.drag_flush_btn)
            ToolBox.random_sleep()
        else:
            # 滑块结束返回情况
            retn_text = self.driver.find_element(
                By.XPATH, "//*[@class='ant-modal-confirm-body']//div").get_attribute('textContent')
            log.info(f"retn_text: {retn_text}")
            if self.user_pass_err_tag in retn_text:
                # 点击登录按钮
                ToolBox.click_button(self.driver, self.tip_btn)
                ToolBox.click_button(self.driver, self.login_bt_xpath)
                log.info("再次点击了登陆按钮")
            elif "网络繁忙" in retn_text:
                # 点击网络繁忙、登录按钮
                ToolBox.click_button(self.driver, self.tip_btn)
                ToolBox.click_button(self.driver, self.login_bt_xpath)
            elif self.too_many_opt_tag in retn_text:
                ToolBox.click_button(self.driver, self.tip_btn)
                ToolBox.click_button(self.driver, self.login_bt_xpath)
                # time.sleep(10)
                self.login_tag = -1
            else:
                self.login_tag = -1

    def get_cookies(self):
        self.login()
        cookies = self.driver.get_cookies()
        return cookies

    def login(self):
        # # 最大化
        # self.driver.maximize_window()
        # 打开登录页面
        self.driver.get(self.login_url)
        # 填写用户名密码
        self.input_user_pass()

        # 验证码登录
        while self.login_tag == 0:
            self.captcha_opt()


class CaptchaVerify:
    # 滑块验证码
    # (方法1：https://blog.csdn.net/weixin_43845191/article/details/124421332，未计算出距离)
    @staticmethod
    # 获取相关背景图
    def getImage(driver):
        # 背景图
        im_info_bg = driver.execute_script(
            'return document.getElementsByClassName("geetest_canvas_bg geetest_absolute")[0].toDataURL("image/png");'
        )

        # base64编码的图片信息
        im_base64_bg = im_info_bg.split(',')[1]
        im_bytes_bg = base64.b64decode(im_base64_bg)

        with open("bg.png", 'wb') as f:
            f.write(im_bytes_bg)
        print('背景图片加载完成')

        # # 获取滑块,这种方式获取的滑块是整张图片，无法计算距离
        # slide_img = driver.find_element(By.XPATH, '/html/body/div[2]/div[2]/div[6]/div/div[1]/div[1]/div/a/div[1]/div')
        # script = '''
        # document.getElementsByClassName("geetest_canvas_bg geetest_absolute")[0].setAttribute("style","display:none");
        # '''
        # driver.execute_script(script)
        # time.sleep(1)
        # slide_img.screenshot('slide.png')

        # # 获取滑块,这种方式获取的滑块也是整张图片，无法计算距离
        # im_info_slide = driver.execute_script(
        #     'return document.getElementsByClassName("geetest_canvas_slice geetest_absolute")[0].toDataURL("image/png");'
        # )
        # im_base64_slide = im_info_slide.split(',')[1]
        # im_bytes_slide = base64.b64decode(im_base64_slide)
        # with open('slide.png','wb')as f:
        #     f.write(im_bytes_slide)
        # print('滑块图片加载完成')

    # 对某元素截图

    @staticmethod
    def save_pic(driver, obj, name):
        try:
            pic_url = driver.save_screenshot("./51job.png")
            # print('%s:截图成功!' % pic_url)

            # 获取元素位置信息
            left = obj.location['x']
            top = obj.location['y']
            right = left + obj.size['width']
            bottom = top + obj.size['height']

            # print('图：' ,name)
            # print('Left %s'%left)
            # print('Top %s' %top)
            # print('Right %s' %right)
            # print('Bottom %s' %bottom)
            # print('')
            im = Image.open('./51job.png')
            im = im.crop((left, top, right, bottom))
            file_name = '51job_' + name + '.png'
            im.save(file_name)
        except BaseException as msg:
            print('%s：截图失败！' % msg)

    @staticmethod
    # 设置元素不可见
    def show_element(driver, element):
        driver.execute_script(
            'arguments[0].style = arguments[1]', element, 'display:block;')

    @staticmethod
    # 设置元素不可见
    def hide_element(driver, element):
        driver.execute_script(
            'arguments[0].style = arguments[1]', element, 'display:none;')

    @staticmethod
    def cut(driver, wait):
        c_background = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, 'canvas.geetest_canvas_bg.geetest_absolute')))
        c_slice = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, 'canvas.geetest_canvas_slice.geetest_absolute')))
        c_full_bg = wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, 'canvas.geetest_canvas_fullbg.geetest_fade.geetest_absolute')))
        CaptchaVerify.hide_element(driver=driver, element=c_slice)
        CaptchaVerify.save_pic(driver, c_background, 'back')  # 隐藏滑块
        CaptchaVerify.show_element(driver, c_slice)  # 所有的
        CaptchaVerify.save_pic(driver, c_slice, 'slice')
        CaptchaVerify.show_element(driver, c_full_bg)
        CaptchaVerify.save_pic(driver, c_full_bg, 'full')  # 隐藏所有的
        # CaptchaVerify.hide_element(driver,element=c_background)
        # CaptchaVerify.save_pic(driver,c_slice,'slice_1')

    # 判断元素是否相同
    @staticmethod
    def is_pixel_equal(bg_image, fullbg_image, x, y):
        '''
        :param bg_image:(Image)缺口图片
        :param fullbg_image: (Image)完整图片
        :param x: (Int)位置x
        :param y: (Int)位置y
        :return:（Boolean）相数是否相同
        '''
        bg_pixel = bg_image.load()[x, y]
        fullbg_pixel = fullbg_image.load()[x, y]
        threshold = 20
        if (abs(bg_pixel[0] - fullbg_pixel[0] < threshold) and abs(bg_pixel[1] - fullbg_pixel[1] < threshold) and abs(
                bg_pixel[2] - fullbg_pixel[2] < threshold)):
            # 如果差值在判断值之内，返回是相同像素
            return True
        else:
            print(x, y)
            # 如果差值在判断值之外，返回不是相同像素
            return False

    @staticmethod
    # 计算滑块移动距离
    def get_distance(bg_image, fullbg_image):
        '''
        :param bg_image: (Image)缺口图片
        :param fullbg_image: (Image)完整图片
        :return: (Int)缺口离滑块的距离
        '''
        distance = 30
        for i in range(distance, fullbg_image.size[0]):
            # 遍历像素点纵坐标
            for j in range(fullbg_image.size[1]):
                # 如果不是相同像素
                if not CaptchaVerify.is_pixel_equal(fullbg_image, bg_image, i, j):
                    # 返回此时横轴坐标就是滑块需要移动的距离
                    return i

    # 拖动滑块
    @staticmethod
    def slide(driver, wait):
        distance = CaptchaVerify.get_distance(Image.open(
            './51job_back.png'), Image.open("./51job_full.png"))
        try:
            slider = wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, 'div.geetest_slider_button')))
            if slider:
                print('********有滑块验证********')
                action_chains = webdriver.ActionChains(driver)
                action_chains.click_and_hold(slider)
                action_chains.pause(0.2)
                action_chains.move_by_offset(distance-10, 0)
                action_chains.pause(0.6)
                action_chains.move_by_offset(5, 0)
                action_chains.pause(0.6)
                action_chains.release()
                action_chains.perform()
                time.sleep(5)
            else:
                print('*******没有滑块验证*********')
        except Exception as e:
            print("*****"+str(e))

    # 点击刷新滑块按钮
    @staticmethod
    def flush(driver):
        flush_button_path = '//a[@class="geetest_refresh_1"]'
        ToolBox.click_button(driver, xpath=flush_button_path)
        time.sleep(random.randint(10, 20))

    @staticmethod
    def CaptchaVerify(driver):
        wait = WebDriverWait(driver, 20)
        CaptchaVerify.cut(driver, wait)
        CaptchaVerify.slide(driver, wait)


class job51login:
    def __init__(self, browser_type: str, platform_info: str, path: str = None, address: str = None, headless: bool = False, version: int = 109):
        """
        初始化WebDriverFactory对象

        :param browser_type: 浏览器名称，支持"chrome"和"selenium"
        :param platform_info: 平台名称
        :param path: 浏览器驱动程序路径，仅在browser为"chrome"时需要
        :param address: 调试地址，仅在browser为"chrome"时需要
        :param headless: 是否启用无头模式，仅在browser为"selenium"时需要
        :param version: 浏览器版本，仅在browser为"selenium"时需要
        """
        self.browser_type = browser_type
        self.headless = headless
        self.version = version
        self.driver_path = path
        self.debugger_address = address
        self.platform_info = platform_info

    def get_driver(self) -> webdriver.Chrome:
        """
        获取浏览器驱动程序对象

        :return: webdriver.Chrome对象
        """
        if self.browser_type == "chrome":
            driver = self.attach_to_browser(
                self.driver_path, self.debugger_address)
        elif self.browser_type == "selenium":
            if self.platform_info == "linux":

                chrome_options = Options()
                # “–no-sandbox”参数是让Chrome在root权限下跑
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                # “–headless”参数是不用打开图形界面
                chrome_options.add_argument('--headless')
                chrome_options.add_argument(
                    'blink-settings=imagesEnabled=false')
                chrome_options.add_argument('--disable-gpu')
                chrome_options.add_argument(
                    '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36')

                # 使用 Chromium 的 WebDriver
                driver_path = "/usr/local/bin/chromedriver"

                # 创建一个自定义的 WebDriver 服务
                service = Service(driver_path, port=8889)

                # 启动服务
                service.start()

                self.driver = uc.Chrome(
                    driver_executable_path=driver_path, options=chrome_options, version_main=103, service=service)

                # options = uc.ChromeOptions()
                # options.version_main = 103
                # options.add_argument('--no-sandbox')
                # options.add_argument('--disable-dev-shm-usage')
                # options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36')
                # driver = uc.Chrome(driver_executable_path="/usr/local/bin/chromedriver", options=options)
                self.driver.execute_script(
                    "Object.defineProperty(navigator, 'platform', {get: function() {return 'Win32';}})")
                log.info(f"driver: {self.driver}")
            else:
                self.driver = uc.Chrome(
                    driver_executable_path=self.driver_path, headless=self.headless, version_main=self.version)
        else:
            raise Exception("Invalid browser name")

    def attach_to_browser(self, driver_path: str, debugger_address: str) -> webdriver.Chrome:
        """
        连接到已经打开的浏览器

        :param driver_path: 浏览器驱动程序路径
        :param debugger_address: 调试地址
        :return: webdriver.Chrome对象
        """
        options = webdriver.ChromeOptions()
        options.debugger_address = debugger_address
        self.driver = webdriver.Chrome(
            executable_path=driver_path, options=options)

    def login(self, name, user, pass_):
        if self.browser_type == 'selenium':
            # 最大化界面
            self.driver.maximize_window()
            print(f'driver {self.driver.title}')

            # 隐式等待时间
            self.driver.implicitly_wait(1200)
            self.driver.get(
                'https://ehire.51job.com/Revision/login')

            # 填写登录信息
            self.user_login(name, user, pass_)
            print(f'完成登录信息填写')

            # 判断是否需要滑块验证
            slidefull_xpath = '/html/body/div[2]/div[2]/div[6]/div/div[1]/div[1]/div/a/div[1]/div'
            while ToolBox.is_element_exist(self.driver, slidefull_xpath):
                # checkVeriImage(driver)
                CaptchaVerify.flush(self.driver)  # 刷新滑块
                CaptchaVerify.CaptchaVerify(self.driver)

        elif self.browser == 'chrome':
            print(self.driver.title)

        # 判断是否登录成功
        loginfailed_xpath = '//*[@id="form1"]/div[3]/div[2]/div[1]'
        loginsuccessed_xpath = '//*[@id="sensor_homepage"]'
        self.driver.implicitly_wait(1200)
        if ToolBox.is_element_exist(self.driver, loginfailed_xpath):
            print('已有用户登录')
            login_tag = 2
            token = None
            guid = None
        elif ToolBox.is_element_exist(self.driver, loginsuccessed_xpath):
            print('成功登录')
            print(f'登录后 url: {self.driver.current_url}')
            print(f'登录后 driver: {self.driver}')
            print(f'登录后 driver title: {self.driver.title}')
            localtoken = self.driver.execute_script(
                'function getLocalStorage(){return localStorage.getItem("imSdkInfo");} return getLocalStorage()')
            print(f"local_token: {localtoken}")
            product_info = json.loads(localtoken).get('productInfo')
            token = product_info.get('token') if product_info else ""
            guid = product_info.get('guid') if product_info else ""
            login_tag = 1
        else:
            print("未进入界面")
            login_tag = 3  # 登录
            token = None
            guid = None
        print('成功登录')
        print(f'登录后 url: {self.driver.current_url}')
        print(f'登录后 driver: {self.driver}')
        print(f'登录后 driver title: {self.driver.title}')
        localtoken = self.driver.execute_script(
            'function getLocalStorage(){return localStorage.getItem("imSdkInfo");} return getLocalStorage()')
        print(f"local_token: {localtoken}")
        product_info = json.loads(localtoken).get('productInfo')
        token = product_info.get('token') if product_info else ""
        guid = product_info.get('guid') if product_info else ""
        login_tag = 1
        self.driver.quit()
        return login_tag, token, guid

    def user_login(self, name, user, pass_):
        already_have_account_xpath = '//div[@class="el-card box-card login_body is-always-shadow"]/div/div[2]/span'
        password_login_log_xpath = '//*[@id="sensor_home_passwordlogin"]'
        huiyuanming_xpath = '//*[@id="pane-password"]/div/div[1]/div/input'
        username_xpath = '//*[@id="pane-password"]/div/div[2]/div/input'
        password_xpath = '//*[@id="pane-password"]/div/div[3]/div/input'
        rememberme_xpath = '//*[@id="sensor_home_remember"]/span[1]/span'
        userAgreement_xpath = '//*[@id="pane-password"]/div/div[4]/div[2]/label/span[1]/span'
        userAgreementBox_xpath = '/html/body/div[3]/div/div[3]/button[2]'
        login_xpath = '//*[@id="sensor_home_login_01"]'
        try:
            ToolBox.is_element_loaded(
                xpath=already_have_account_xpath, driver=self.driver)
            ToolBox.click_button(
                self.driver, xpath=already_have_account_xpath)
            print('\t已有账户,直接登录')
            ToolBox.click_button(
                self.driver, xpath=password_login_log_xpath)
            print('\t1.密码登录')
        except:
            ToolBox.click_button(
                self.driver, xpath=password_login_log_xpath)
            print('\t1.密码登录')
        ToolBox.input_text(
            driver=self.driver, xpath=huiyuanming_xpath, text=user)
        print("\t2.输入会员名")
        ToolBox.input_text(
            driver=self.driver, xpath=username_xpath, text=name)
        print("\t3.输入用户名")
        ToolBox.input_text(
            driver=self.driver, xpath=password_xpath, text=pass_)
        print("\t4.输入密码")
        # ToolBox.click_button(driver=driver,xpath = rememberme_xpath)
        # print("\t5.点击记住我")
        # ToolBox.click_button(driver=driver,xpath=userAgreement_xpath)
        # print("\t6.同意用户协议")
        ToolBox.click_button(driver=self.driver, xpath=login_xpath)
        print("\t7.点击登录按钮")
        time.sleep(10)
