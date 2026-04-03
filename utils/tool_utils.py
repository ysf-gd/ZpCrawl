# -*- coding: utf-8 -*-

import argparse
import base64
import datetime
import io
import json
import os
import random
import re
import sys
import time
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote

import pymongo
import requests
import selenium.webdriver.support.ui as ui
from bson import ObjectId
from PIL import Image
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import By, WebDriver
from selenium.webdriver.support import expected_conditions as EC

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import setting
from db.mongodb import MongoDB
from utils.log import log


class ToolBox:
    def __init__(self):
        pass

    @staticmethod
    def random_sleep(num: int = 0) -> None:
        """
        随机睡眠 1 到 3 秒钟

        Args:
        num: int, 睡眠时间

        Returns:
            无
        """
        if num:
            time.sleep(num)
        else:
            time.sleep(random.randint(2, 4))

    @staticmethod
    # 判断元素是否存在
    def is_element_exist(driver, xpath: str, timeout: int=100):
        try:
            driver.find_element(By.XPATH,xpath)
            return True
        except:
            return False

    @staticmethod
    def calculate_distance(value: int) -> Dict[str, int]:
        """
        计算滑动距离

        Args:
        value: int, 滑动距离的值

        Returns:
        dict, 包含滑动距离的字典
        """
        num = 0
        value += 19
        v = 0
        t = 0.2
        mid = value * 7 / 8
        num_list = []
        while num < value:
            if num < mid:
                a = 2
            else:
                a = -3
            s = v * t + 0.5 * a * (t ** 2)
            v = v + a * t
            num += s
            num_list.append(round(s))

        back_tracks = [-3, -3, -2, -2, -2, -2, -2, -1, -1, -2, -1, -1, -0.5]
        tracks = {'num_list': num_list, 'back_tracks': back_tracks}
        return tracks

    @staticmethod
    def is_element_loaded(driver: WebDriver, xpath: str, timeout: int = 30) -> bool:
        """
        判断元素是否存在

        Args:
        driver: WebDriver, 浏览器对象
        xpath: str, 元素的xpath规则
        timeout: int, 超时时间，默认为10秒

        Returns:
        bool, 元素是否存在
        """
        try:
            if ("/" not in xpath):
                ui.WebDriverWait(driver, timeout).until(
                    EC.visibility_of_element_located((By.ID, xpath)))
            else:
                ui.WebDriverWait(driver, timeout).until(
                    EC.visibility_of_element_located((By.XPATH, xpath)))
            return True
        except TimeoutException:
            return False

    @staticmethod
    def is_element_click(elem):
        count_ = 3
        while count_ >= 0:
            if elem.is_displayed() and elem.is_enabled():
                return True
            else:
                ToolBox.random_sleep(5)
                count_ -= 1
        return False

    @staticmethod
    def input_text(driver: WebDriver, xpath: str, text: str, timeout: int = 10, isdel: bool = True) -> None:
        """
        输入文本

        Args:
        driver: WebDriver, 浏览器对象
        xpath: str, 输入框的xpath规则
        text: str, 要输入的文本
        timeout: int, 超时时间，默认为10秒
        """
        if ToolBox.is_element_loaded(driver, xpath):
            element = driver.find_element(By.XPATH, xpath)
            assert ToolBox.is_element_click(element), "input_elem: 不可点击"
            element.click()
            ToolBox.random_sleep()
            if isdel:
                element.send_keys(Keys.CONTROL + "a")
                element.send_keys(Keys.DELETE)
            element.send_keys(text)
        ToolBox.random_sleep()

    @staticmethod
    def click_button(driver: WebDriver, xpath: str, timeout: int = 20) -> None:
        """
        点击按钮

        Args:
        driver: WebDriver, 浏览器对象
        xpath: str, 按钮的xpath规则
        timeout: int, 超时时间，默认为10秒
        """
        if ToolBox.is_element_loaded(driver, xpath):
            driver.find_element(By.XPATH, xpath).click()
            # 假设要点击的元素是 element
            # actions = ActionChains(driver)
            # actions.move_to_element(driver.find_element(By.XPATH, xpath)).click().perform()
        ToolBox.random_sleep()

    @staticmethod
    def scroll_page(driver: WebDriver):
        scroll_event_id = random.randint(1, 3)
        if scroll_event_id == 1:  # 使用按键 ↓ 移动页面
            for i in range(random.randint(5, 12)):
                driver.find_element(
                    By.TAG_NAME, 'body').send_keys(Keys.ARROW_DOWN)
                ToolBox.random_sleep()
        elif scroll_event_id == 2:  # 使用 page down移动页面
            for i in range(random.randint(4, 10)):
                driver.find_element(
                    By.TAG_NAME, 'body').send_keys(Keys.PAGE_DOWN)
                ToolBox.random_sleep()
        elif scroll_event_id == 3:  # 使用 end 移动页面
            driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)
        else:
            pass

    @staticmethod
    def replace_spaces_and_newlines(s, tag=None):
        """
        使用正则表达式将字符串中的空白字符替换为一个空格。
        """
        if tag == 10:
            return s.replace('\n', '')
        elif tag == 32:
            return s.replace(' ', '')
        else:
            return s.replace('\n', '').replace(' ', '')

    @staticmethod
    def close_all_windows_except_main(driver, main_window_handle):
        # 获取所有窗口句柄
        all_window_handles = driver.window_handles
        # 关闭除主窗口外的所有窗口
        for window_handle in all_window_handles:
            if window_handle != main_window_handle:
                driver.switch_to.window(window_handle)
                driver.close()
        # 切换回主窗口
        driver.switch_to.window(main_window_handle)
        return driver

    @staticmethod
    def re_findone(regex: str, s: str) -> Optional[str]:
        result = re.findall(regex, s)
        if result:
            return result[0]
        return None

    @staticmethod
    def salary_tool(salary: str):
        # re.findall(r"(\d+)", salary)
        pass

    @staticmethod
    def init_arg_parse():
        parser = argparse.ArgumentParser()
        parser.add_argument('--system', type=str, default="win")  # linux
        args = parser.parse_args()
        log.info(f"InitArgParse  args: {args}")
        return args


class SpiderTool:
    @ staticmethod
    def get_db(uri):
        db = MongoDB(url=uri, db="HrTalent")
        return db

    @ staticmethod
    def check_data_exists_in_database(data_info, resume_info, db):
        # 姓名（剔除**和先生等干扰词）+性别+工作年限+学校+专业+学位+薪资+期望职位+最近职位+公司+时间
        # 函数用于根据几个字段判断数据库中是否已存在数据
        # 如果有数据则返回True，没有数据则返回False
        id_card = data_info.get("id_card")
        md5 = data_info.get("md5")
        email = data_info.get("email")
        phone = data_info.get("phone")
        resume_id = data_info.get("resume_id")

        log.info(f"md5: {md5}")

        age = data_info.get("age")
        name = data_info.get("name")
        major = data_info.get("major")
        degree = data_info.get("degree")
        gender = data_info.get("gender")
        college = data_info.get("college")
        work_year = data_info.get("work_year")
        work_company = data_info.get("work_company")
        work_industry = data_info.get("work_industry")
        work_position = data_info.get("work_position")
        if id_card:
            res_count = db.count(resume_info, {"id_card": id_card})
        elif md5:
            res_count = db.count(resume_info, {"md5": md5})
        elif email:
            res_count = db.count(resume_info, {"email": email})
        elif phone:
            res_count = db.count(resume_info, {"phone": phone})
        elif resume_id:
            res_count = db.count(resume_info, {"resume_id": resume_id})
        elif name:
            if ("*" in name) or ("先生" in name) or ("女士" in name):
                res_count = db.count(resume_info, {"name": {"$regex": f"^{surname}"}, "gender": gender, "age": age, "work_year": work_year, "major": major, "college": college, "degree": degree, "work_company": work_company, "work_position": work_position, "work_industry": work_industry})
            else:
                res_count = db.count(resume_info, {"name": name, "gender": gender, "age": age, "work_year": work_year, "major": major, "college": college, "degree": degree, "work_company": work_company, "work_position": work_position, "work_industry": work_industry})
        else:
            res_count = 0
        return res_count

    @ staticmethod
    def save_to_db(data_info, resume_info, db):
        if data_info.get("md5"):
            res_count = SpiderTool.check_data_exists_in_database(data_info, resume_info, db)
            log.info(f"res_count: {res_count}")
            if res_count == 0:
                x = db.add(resume_info, data=data_info)
        else:
            log.info(f"not md5...")

    @staticmethod
    def save_to_file(job_name, info, file_path, file_tag):
        job_name = job_name.replace("/", "&")
        file_name = str(round(time.time())) + "_" + job_name + file_tag + ".json"
        path = file_path + file_name
        with open(path, "w", encoding="utf8") as f:
            json.dump(info, f, ensure_ascii=False)
        log.info(f"save file: {file_name}")
        return file_name

    @staticmethod
    def check_id(resume_info, db, res_id, geek_md5=None, geek_md5_2=None, user_id=None):
        expect_count = 0
        if res_id:
            resume_count = db.count(resume_info, {"resume_id": res_id})  # 是否存在
        else:
            resume_count = 0

        geek_count = db.count(resume_info, {"geek_md5": geek_md5})  # 是否更新
        if not geek_count and geek_md5_2:
            geek_count = db.count(resume_info, {"geek_md5": geek_md5_2})  # 是否更新

        if resume_count != 0 and geek_count != 0:  # 存在-不需更新
            expect_count = 1
        # TODO 更新方法未完成
        elif resume_count != 0 and geek_count == 0:  # 存在-需更新
            expect_count = 1
            log.info(f"需要执行更新操作: {user_id}  {geek_md5}")
        elif resume_count == 0 and geek_count != 0:  # 不存在-不需更新（异常）
            expect_count = 1
            log.info(f"是否新增判断异常: {user_id}  {geek_md5}")
        elif resume_count == 0 and geek_count == 0:  # 不存在-需更新（新增）
            pass
        return expect_count

    @staticmethod
    def update_cookie(plt_name, act_user, db, cookie_dict):
        # cookie_dict = {
        #     "wd_guid": "e29c5511-233e-4dda-8fcb-07ce89cdc816",
        #     "historyState": "state",
        #     "_bl_uid": "X5lULi1Flwt1hnc7Xykvc661I9v0",
        #     "__g": "-",
        #     "boss_login_mode": "app",
        #     "wt2": "DT8fARMyLjVabU65njiOML4-FGRarGgLxdT70KOWW4OQdWrkcfCDNEYoNQDTW9yH4K7yhoNgsXdQuXVQqWqINrQ~~",
        #     "wbg": "1",
        #     "__c": "1688954254",
        #     "__a": "55436253.1686101503.1688695680.1688954254.249.20.7.249"
        # }
        query = {f"{plt_name}.account.user": act_user}
        documents = db.find(coll_name="crawl_info", condition=query, limit=1)
        document = documents[0]
        if document:
            # 获取用户所在的 account 列表
            accounts = document[plt_name]["account"]
            # 查找对应的账号
            for account in accounts:
                if account["user"] == act_user:
                    # 更新用户的 cookies
                    account["cookies"] = cookie_dict
                    # 更新文档
                    db.update("crawl_info", document, query)
                    break

    @staticmethod
    def update_count(db, plt_name, crawl_info, user, count, _id):
        filter = {"_id": ObjectId(_id)}
        update = {
            '$set': {
                f'{plt_name}.account.$[elem].count': count
            }
        }
        array_filters = [
            {
                'elem.user': user
            }
        ]
        collection = db.get_collection(crawl_info)
        collection.update_one(filter, update, array_filters=array_filters)

    @staticmethod
    def update_account_status(db, plt_name, crawl_info, user, status, _id):
        filter = {"_id": ObjectId(_id)}
        update = {
            '$set': {
                f'{plt_name}.account.$[elem].status': status
            }
        }
        array_filters = [
            {
                'elem.user': user
            }
        ]
        collection = db.get_collection(crawl_info)
        collection.update_one(filter, update, array_filters=array_filters)

    @staticmethod
    def update_position_status(db, _id, plt_name, crawl_info, job_name, segs=None, total_count=None, page=0):
        query = {"_id": ObjectId(_id)}
        data = f"{plt_name}.position_status.{job_name}"
        if total_count:
            db.update(crawl_info, {f"{data}.page{page}_count": total_count, f"{data}.keys": segs}, query)
            if page == 2 and total_count > 800:
                log.warning(f"search tags or total_count warning: {job_name}  {segs}  {total_count}")
        else:
            if page:
                db.update(crawl_info, {f"{data}.page": page}, query)
            else:
                db.update(crawl_info, {f"{data}.status": True}, query)

    @staticmethod
    def get_position_info(db, plt_name, crawl_info, job_name):
        position = db.get_collection(crawl_info).find_one({}, {f"{plt_name}.position_status.{job_name}": 1})
        job_name_info = position[plt_name]["position_status"].get(job_name)
        if job_name_info:
            status = job_name_info.get("status", False)
            page = job_name_info.get("page", 0)
            if isinstance(page, int):
                page += 1
            else:
                page = 1
            return status, page
        else:
            return False, 1


class CrontabFunc:
    def process_log() -> None:
        """
        处理日志文件的函数

        Args:
            log_file (str): 日志文件路径

        Returns:
            None
        """

        # 指定日志文件目录
        directory = f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/log/"
        # directory = setting.LOG_PATH

        # 获取当前日期和时间
        now = datetime.datetime.now()

        # 计算昨天的日期
        yesterday = now - datetime.timedelta(days=1)
        yesterday_date = datetime.datetime(yesterday.year, yesterday.month, yesterday.day, 22, 0, 0)
        log.info(f"yesterday: {yesterday_date}")

        # 遍历目录下的文件
        for root, dirs, files in os.walk(directory):
            for file_ in files:
                file_path = os.path.join(root, file_)
                if "plugin" in file_path:
                    continue
                # 获取文件的修改时间
                timestamp = os.path.getmtime(file_path)
                modified_date = datetime.datetime.fromtimestamp(timestamp)
                # 判断文件是否是昨天以前的文件
                if modified_date < yesterday_date:
                    log.info(f"删除文件: {modified_date}   {file_path}")
                    os.remove(file_path)

    def sync_database() -> None:
        plt_info = setting.SYSTEM.get("linux")
        db_url = plt_info.get("url")
        coll = plt_info.get("crawl_info")
        database = plt_info.get("database")

        db = MongoDB(url=db_url, db=database)
        collection = db.get_collection(coll)

        _id = ""
        coll_dict = {}
        rest_list = collection.find({})
        for rest_ in rest_list:
            _id = rest_.get("_id")
            coll_dict["boss"] = rest_.get("boss")
            coll_dict["job51"] = rest_.get("job51")
            coll_dict["liepin"] = rest_.get("liepin")
            coll_dict["zhilian"] = rest_.get("zhilian")

        for name, val in coll_dict.items():
            account_list = val.get("account")
            for account in account_list:
                user = account.get("user")
                if _id:
                    # 更新数量
                    SpiderTool.update_count(db, name, coll, user, 0, _id)
                    SpiderTool.update_account_status(db, name, coll, user, True, _id)

                    # 更新position_statsu为{}
                    collection.update_one({}, {"$set": {f"{name}.position_status": {}}})
                    log.info(f"{user} count重置完成!")


class ExtractResume:
    def extract_degree(self, degree: str) -> str:
        """
        从学历字符串中提取学历信息。

        Parameters:
            degree (str): 学历字符串。

        Returns:
            str: 提取到的学历信息。
            如果学历字符串中包含 "不限"，则返回空字符串
            如果包含 "大专"，则返回 "大专"
            如果包含 "博士"，则返回 "博士"
            如果包含 "硕士" 或 "研究"，则返回 "硕士"
            如果包含 "本科"，则返回 "本科"
            其他情况返回空字符串。
        """
        if "不限" in degree:
            return ""
        elif "大专" in degree:
            return "大专"
        elif "博士" in degree:
            return "博士"
        elif "硕士" in degree or "研究" in degree:
            return "硕士"
        elif "本科" in degree:
            return "本科"
        else:
            return ""

    def extract_work_location(self, work_location: str) -> str:
        """
        从工作地点信息中提取城市名称。

        Parameters:
            work_location (str): 工作地点字符串。

        Returns:
            str: 提取到的城市名称。根据工作地点所在的区域进行匹配，返回对应的城市名称。
            如果工作地点的区域存在于 district_to_city 字典中，则返回对应的城市名称；
            如果不存在匹配的城市名称，则默认返回 "深圳"。
        """
        district_to_city = {
            "福田区": "深圳",
            "罗湖区": "深圳",
            "南山区": "深圳",
            "盐田区": "深圳",
            "宝安区": "深圳",
            "龙岗区": "深圳",
            "龙华区": "深圳",
            "坪山区": "深圳",
            "光明区": "深圳",
            "大鹏新区": "深圳",
            "深圳": "深圳"
        }
        city_name = district_to_city.get(work_location)
        city_name = city_name if city_name else "深圳"
        return city_name

    def extract_gender(self, text: str) -> str:
        """
        判断字符串中的性别。

        Parameters:
            text (str): 输入的字符串。

        Returns:
            str: 如果字符串中包含 "男"，则返回 "男"；如果字符串中包含 "女"，则返回 "女"；其他情况返回空字符串。
        """
        if '男' in text:
            return '男'
        elif '女' in text:
            return '女'
        else:
            return ''

    def extract_major(self, major: str) -> List[str]:
        """
        从专业信息中提取专业列表。

        Parameters:
            major (str): 专业字符串。

        Returns:
            List[str]: 提取到的专业列表。如果专业信息为"不限"，则返回空列表；
            否则，将专业字符串按照"、"进行分割，返回分割后的专业列表。
        """
        if "不限" in major:
            major_list = []
        else:
            major_list = major.split("、")
        return major_list

    def extract_work_year(self, work_year: str) -> Tuple[Optional[int], Optional[int]]:
        """
        从工作年限信息中提取最小和最大工作年限。

        Parameters:
            work_year (str): 工作年限字符串。

        Returns:
            Tuple[Optional[int], Optional[int]]: 提取到的最小和最大工作年限。
            如果工作年限字符串为空，则返回 (None, None)；
            如果只有一个数字表示的工作年限，则返回该数字和 None；
            如果有两个数字表示的工作年限，则返回这两个数字的值；
            如果无法提取到最小和最大工作年限，则返回 (None, None)。
        """
        if not work_year:
            min_work_year = None
            max_work_year = None
        else:
            result = re.findall(r"(\d+)", work_year)
            if len(result) == 1:
                min_work_year = int(result[0])
                max_work_year = None
            elif len(result) >= 2:
                min_work_year = int(result[0])
                max_work_year = int(result[1])
            else:
                min_work_year = None
                max_work_year = None

        return min_work_year, max_work_year


class MakePosition:
    def __init__(self, uri):
        self.uri = uri
        self.boss_task_dict = {}
        self.job51_task_dict = {}
        self.liepin_task_dict = {}
        self.zhilian_task_dict = {}
        self.extract_resume = ExtractResume()

        self.db = self.get_db()

    def get_db(self):
        uri = "mongodb://high:invt@172.16.165.95:27017/HrTalent?retryWrites=true&connectTimeoutMS=10000&authSource=HrTalent&authMechanism=SCRAM-SHA-1"
        # uri = "mongodb://localhost:27016/"
        client = pymongo.MongoClient(uri)
        db = client.HrTalent  # 创建数据库
        return db

    def update_db(self, obj_id, plt, task_dict):
        client = pymongo.MongoClient(self.uri)
        db = client.HrTalent  # 创建数据库
        collection = db.crawl_info
        collection.update_many({}, {"$set": {f"{plt}.position": task_dict}})

    def make_boss_position(self, position_name, search_tags, work_location, gender, degree, major, min_work_year, max_work_year):
        boss_args = {
            "city_name": {"深圳": "101280600"},  # filterParams 期望城市
            "gender": {"男": 1, "女": 0, "不限": -1},
            "degree": {"中专": "208,205", "高中": "206,205", "大专": "202,205", "本科": "203,201", "硕士": "204,201", "博士": "205,205"},  # degree 学历、院校
            "work_year": "-1,-1",
            "age": "-1,-1",
            "major": {"计算机": 60016, "电力电气": 60007, "通信": 60008, "自动化": 60034},  # 电子信息类：60008
            "activeness": {"0": 0, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5},  # 活跃度
            "status": {"no_limit": "-1", "leaving": "701", "no_think": "702", "thinking": "703", "one_month": "704"},  # 求职状态
            "filterViewed": 1,  # 1：过滤14天已查看， 0：不过滤
        }
        work_location = work_location if work_location else "深圳"
        work_location_code = boss_args.get("city_name").get(work_location)
        gender_code = boss_args.get("gender").get(gender, -1)
        degree_code = boss_args.get("degree").get(degree, "203,201")
        if min_work_year and max_work_year:
            work_year = f"{min_work_year},{max_work_year}"
        elif min_work_year and not max_work_year:
            work_year = f"{min_work_year},20"
        else:
            work_year = "-1,-1"

        if major:
            major_code = ""
            for i in major:
                code = boss_args.get("major").get(i)
                if code:
                    major_code += str(code) + " "

        quote_tags = []

        for search_tag in search_tags:
            quote_tags.append(quote(search_tag))
        search_tags = "+".join(quote_tags) if quote_tags else quote_tags
        task_dict = {
            "job_id": "",
            "keywords": search_tags,  # 搜索关键字
            "city": work_location_code,
            "gender": gender_code,
            "experience": work_year,
            "salary": "-1,-1",
            "age": "-1,-1",
            "school_level": "-1",
            "apply_status": "701,703,704",
            "degree": degree_code,
            "view_resume": "1",
            "switch_freq": "0",
            "geek_job_requirements": "0",
            "majorCodes": "60034,60007,60008,60016",
            "activeness": 2,  # 今日活跃
            "sort_type": 3,
            "city_code": work_location_code,
            "city_name": work_location
        }
        self.boss_task_dict[position_name] = [task_dict]

    def make_liepin_position(self, position_name, search_tags, work_location, gender, degree, major, min_work_year, max_work_year):
        liepin_args = {
            "wantDqs": {"深圳": "050090"},
            "eduLevels": {"大专": '["040","030","010","050"]', "本科": '["040","030","010"]', "硕士": '["030","010"]', "博士": '["010"]'},
            "sex": {"男": "1", "女": "0", "不限": ""}
        }
        work_location = work_location if work_location else "深圳"
        wantDqs = liepin_args.get("wantDqs").get(work_location, "")
        eduLevels = liepin_args.get("eduLevels").get(degree, '["040","030","010"]')
        sex = liepin_args.get("sex").get(gender, "")
        min_work_year = str(min_work_year) if min_work_year else ""
        max_work_year = str(max_work_year) if max_work_year else ""

        search_tags = " ".join(search_tags) if search_tags else search_tags
        payload = '{"nowDqs":"","wantDqs":"' + wantDqs + '","onlyLatestWorkExp":"","workYearsLow":"' + min_work_year + '","workYearsHigh":"' + max_work_year + '","graduate":false,"eduLevels":' + str(eduLevels) + ',"eduLevelTz":false,"studyAbroad":false,"industrys":"","nowJobTitles":"","wantIndustry":"","wantJobTitles":"","userHope":"","modifytimeType":"","workAbroad":false,"managerial":false,"languageSkills":[],"languageContent":"","wantSalaryLow":"","wantSalaryHigh":"","nowSalaryLow":"","nowSalaryHigh":"","sex":"' + sex + '","nowCompKind":"","resLanguage":"","ageLow":"","ageHigh":"","filterViewed":true,"filterChat":false,"filterDownload":false,"resumetype":"0","sortType":"0","skId":"","fkId":"","searchType":"0","curPage":0,"pageSize":"","keyword":"'+ search_tags +'","anyKeyword":"0","jobName":"","jobPeriod":"0","compName":"","compPeriod":"0","school":"","major":"","version":"","schoolKindList":[],"eduLevelTzCode":"","activeStatus":"02"}'
        task_dict = {
            "searchParamsInputVo": f'{payload}',
            "version": "V5",
            "logForm": '{"ckId":"30f1594c-5fa4-42e6-a781-c3cbf42d725d","skId":"9f5e8777-5a5d-491c-8def-883f0c84b81b","fkId":"9f5e8777-5a5d-491c-8def-883f0c84b81b","searchScene":"button"}'
        }
        self.liepin_task_dict[position_name] = [task_dict]

    def make_zhilian_position(self, position_name, search_tags, work_location, gender, degree, major, min_work_year, max_work_year):
        task_dict = {}
        zhilian_args = {
            "expectedCityIds": {"深圳": 765},
            "educations": {"大专": ["5", "4", "3", "10", "1"], "本科": ["4", "3", "10", "1"], "硕士": ["3", "10", "1"], "博士": ["1"]},
            "sex": {"男": "1", "女": "0", "不限": ""}
        }
        work_location = work_location if work_location else "深圳"
        expected_city_ids = zhilian_args.get("expectedCityIds").get(work_location) if work_location else 765
        educations = zhilian_args.get("educations").get(degree) if degree else []
        filtering_read = True  # 过滤我已经聊过
        search_tags = " ".join(search_tags) if search_tags else search_tags

        task_dict = {
            "activeTime": 3,  # 活跃日期
            "expectedCityIds": [expected_city_ids],  # 深圳
            "conditions": [{
                "exactMatch": False,
                "key": "KEYWORD",
                "values": [search_tags]
            }],
            "careerStates": ["2", "1", "4"],
            "educations": educations,  # 本科条件  硕士: ["3", "10", "1"]  mba/emi: ["10", "1"]  博士： ["1"]
            "filteringChatted": False,  # 过滤我已经聊过
            "filteringRead": filtering_read,  # 过滤已经查看
            "filteringOtherChatted": False,  # 过滤同事已经聊过
            "matchLatestWorkExperience": False,  # 看近一段工作相关
            "filteringDownloaded": False,  # 过滤获取虚拟号码
            "pageNo": 1,
            "pageSize": 20,
            "schoolNatures": ["UNIFIED"],  # 统招
            "searchExperimentalGroup": "EXPERIMENT",
            "frontExperiment": False,
            "firstPageCacheable": False,
            "sort": {
                "type": "RELEVANCE",  # RELEVANCE（相关度排序）  TIME（时间排序）  COMPLEX（默认排序）
                "version": 17
            }
        }

        if min_work_year and max_work_year:
            task_dict["minWorkYears"] = min_work_year
            task_dict["maxWorkYears"] = max_work_year
        elif min_work_year and not max_work_year:
            task_dict["minWorkYears"] = min_work_year
            task_dict["maxWorkYears"] = 99
        elif not min_work_year and max_work_year:
            task_dict["minWorkYears"] = 1
            task_dict["maxWorkYears"] = max_work_year
        self.zhilian_task_dict[position_name] = [task_dict]

    def make_job51_position(self, position_name, search_tags, work_location, gender, degree, major, min_work_year, max_work_year):
        job51_args = {
            'expectJobArea':{'深圳':'040000'},
            'degree':{'不限': '', '大专':"5", '本科': '6', '硕士': '7', "博士": '8', '及以上':'99', '':'' },
            'sex':{'男':'0', '女':'1'},
            'major' : {
                   '哲学类' : '1100',
                    '哲学' : '1101',
                    '逻辑学' : '1102',
                    '宗教学' : '1103',
                    '经济学类' : '1000',
                    '经济学' : '1001',
                    '经济统计学' : '1021',
                    '国民经济管理' : '1022',
                    '资源与环境经济学' : '1023',
                    '商务经济学' : '1024',
                    '能源经济' : '1025',
                    '劳动经济学' : '1026',
                    '经济工程' : '1027',
                    '数字经济' : '1028',
                    '区域经济学' : '1029',
                    '产业经济学' : '1030',
                    '数量经济学' : '1031',
                    '政治经济学' : '1032',
                    '财政学类' : '9600',
                    '财政学' : '9601',
                    '金融学类' : '9700',
                    '金融学' : '9701',
                    '金融工程' : '9702',
                    '保险学' : '9703',
                    '投资学' : '9704',
                    '金融数学' : '9705',
                    '信用管理' : '9706',
                    '经济与金融' : '9707',
                    '精算学' : '9708',
                    '互联网金融' : '9709',
                    '经济与贸易类' : '9800',
                    '国际经济与贸易' : '9801',
                    '管理科学与工程类' : '0200',
                    '管理科学' : '0201',
                    '信息管理与信息系统' : '0202',
                    '工程管理' : '0204',
                    '房地产开发与管理' : '0208',
                    '保密管理' : '0209',
                    '邮政管理' : '0210',
                    '大数据管理与应用' : '0211',
                    '工程审计' : '0212',
                    '计算金融' : '0213',
                    '应急管理' : '0214',
                    '工商管理类（管理学）' : '0300',
                    '工商管理' : '0301',
                    '市场营销' : '0302',
                    '会计学' : '0303',
                    '财务管理' : '0304',
                    '国际商务' : '0308',
                    '资产评估' : '0314',
                    '审计学' : '0317',
                    '物业管理' : '0320',
                    '人力资源管理' : '0323',
                    '体育经济与管理' : '0324',
                    '财务会计教育' : '0325',
                    '市场营销教育' : '0326',
                    '零售业管理' : '0327',
                    '创业管理' : '0333',
                    '文化产业管理' : '0338',
                    '电子商务类（管理学）' : 'C100',
                    '电子商务' : 'C101',
                    '电子商务及法律' : 'C102',
                    '物流管理与工程类' : '9A00',
                    '物流管理' : '9A01',
                    '物流工程' : '9A02',
                    '供应链管理' : '9A03',
                    '旅游管理类' : '9B00',
                    '旅游管理' : '9B01',
                    '酒店管理' : '9B02',
                    '会展经济与管理' : '9B03',
                    '公共管理类（管理学）' : '0400',
                    '行政管理' : '0401',
                    '公共事业管理' : '0402',
                    '劳动与社会保障' : '0403',
                    '土地资源管理' : '0404',
                    '公共关系学' : '0408',
                    '城市管理' : '0422',
                    '海关管理' : '0423',
                    '交通管理' : '0424',
                    '健康服务与管理' : '0425',
                    '海警后勤管理' : '0426',
                    '医疗产品管理' : '0427',
                    '医疗保险' : '0428',
                    '养老服务管理' : '0429',
                    '海事管理' : '0432',
                    '海关检验检疫安全' : '0433',
                    '海外安全管理' : '0434',
                    '农业经济管理类' : '9C00',
                    '农林经济管理' : '9C01',
                    '工业工程类' : '9D00',
                    '标准化工程' : '9D01',
                    '质量管理工程' : '9D02',
                    '图书情报与档案管理类' : '3500',
                    '图书馆学' : '3501',
                    '信息资源管理' : '3502',
                    '中国语言文学类' : '9000',
                    '汉语言文学' : '9001',
                    '汉语言' : '9002',
                    '汉语国际教育' : '9003',
                    '中国少数民族语言文学' : '9004',
                    '古典文献学' : '9005',
                    '应用语言学' : '9006',
                    '秘书学' : '9007',
                    '中国语言与文化' : '9008',
                    '外国语言文学类' : '9E00',
                    '阿尔巴尼亚语' : '9E01',
                    '阿非利卡语' : '9E02',
                    '阿姆哈拉语' : '9E03',
                    '阿塞拜疆语' : '9E04',
                    '爱尔兰语' : '9E05',
                    '爱沙尼亚语' : '9E06',
                    '白俄罗斯语' : '9E07',
                    '保加利亚语' : '9E08',
                    '比斯拉马语' : '9E09',
                    '冰岛语' : '9E10',
                    '波兰语' : '9E11',
                    '茨瓦纳语' : '9E12',
                    '达里语' : '9E13',
                    '丹麦语' : '9E14',
                    '徳语' : '9E15',
                    '德顿语' : '9E16',
                    '迪维希语' : '9E17',
                    '恩徳贝莱语' : '9E18',
                    '梵语巴利语' : '9E19',
                    '斐济语' : '9E20',
                    '芬兰语' : '9E21',
                    '格鲁吉亚语' : '9E22',
                    '哈萨克语' : '9E23',
                    '豪萨语' : '9E24',
                    '荷兰语' : '9E25',
                    '吉尔吉斯语' : '9E26',
                    '加泰罗尼亚语' : '9E27',
                    '柬埔寨语' : '9E28',
                    '捷克语' : '9E29',
                    '科摩罗语' : '9E30',
                    '克里奥尔语' : '9E31',
                    '克罗地亚语' : '9E32',
                    '库尔德语' : '9E33',
                    '库克群岛毛利语' : '9E34',
                    '拉脱维亚语' : '9E35',
                    '老挝语' : '9E36',
                    '立陶宛语' : '9E37',
                    '隆迪语' : '9E38',
                    '卢森堡语' : '9E39',
                    '卢旺达语' : '9E40',
                    '罗马尼亚语' : '9E41',
                    '马达加斯加语' : '9E42',
                    '马耳他语' : '9E43',
                    '马来语' : '9E44',
                    '马其顿语' : '9E45',
                    '毛利语' : '9E46',
                    '蒙古语' : '9E47',
                    '孟加拉语' : '9E48',
                    '缅甸语' : '9E49',
                    '尼泊尔语' : '9E50',
                    '纽埃语' : '9E51',
                    '挪威语' : '9E52',
                    '旁遮普语' : '9E53',
                    '皮金语' : '9E54',
                    '普什图语' : '9E55',
                    '切瓦语' : '9E56',
                    '萨摩亚语' : '9E57',
                    '塞尔维亚语' : '9E58',
                    '塞苏陀语' : '9E59',
                    '桑戈语' : '9E60',
                    '僧伽罗语' : '9E61',
                    '绍纳语' : '9E62',
                    '斯洛伐克语' : '9E63',
                    '斯洛文尼亚语' : '9E64',
                    '斯瓦希里语' : '9E65',
                    '索马里语' : '9E66',
                    '塔吉克语' : '9E67',
                    '塔玛齐格特语' : '9E68',
                    '泰米尔语' : '9E69',
                    '泰语' : '9E70',
                    '汤加语' : '9E71',
                    '提格雷尼亚语' : '9E72',
                    '土耳其语' : '9E73',
                    '土库曼语' : '9E74',
                    '乌尔都语' : '9E75',
                    '乌克兰语' : '9E76',
                    '乌兹别克语' : '9E77',
                    '希伯来语' : '9E78',
                    '希腊语' : '9E79',
                    '匈牙利语' : '9E80',
                    '亚美尼亚语' : '9E81',
                    '印地语' : '9E82',
                    '印度尼西亚语' : '9E83',
                    '约鲁巴语' : '9E84',
                    '越南语' : '9E85',
                    '爪哇语' : '9E86',
                    '祖鲁语' : '9E87',
                    '英语' : '9E89',
                    '俄语' : '9E90',
                    '法语' : '9E91',
                    '西班牙语' : '9E92',
                    '阿拉伯语' : '9E93',
                    '日语' : '9E94',
                    '波斯语' : '9E95',
                    '朝鲜语' : '9E96',
                    '菲律宾语' : '9E97',
                    '葡萄牙语' : '9E98',
                    '瑞典语' : '9E99',
                    '意大利语' : '9EA0',
                    '世界语' : '9EA1',
                    '拉丁语' : '9EA2',
                    '翻译' : '9EA3',
                    '商务英语' : '9EA4',
                    '新闻传播学类' : '3900',
                    '新闻学' : '3901',
                    '广告学' : '3903',
                    '编辑出版学' : '3904',
                    '传播学' : '3905',
                    '广播电视学' : '3907',
                    '网络与新媒体' : '3908',
                    '数字出版' : '3909',
                    '时尚传播' : '3910',
                    '新闻传播学类（交叉专业）' : '7800',
                    '电气类' : '9500',
                    '能源互联网工程' : '9501',
                    '电气工程及其自动化' : '9502',
                    '智能电网信息工程' : '9503',
                    '光源与照明' : '9504',
                    '电气工程与智能控制' : '9505',
                    '电机电器智能化' : '9506',
                    '自动化类（工学）' : '9F00',
                    '自动化' : '9F01',
                    '轨道交通信号与控制' : '9F02',
                    '机器人工程' : '9F03',
                    '邮政工程' : '9F04',
                    '核电技术与控制工程' : '9F05',
                    '智能装备与系统' : '9F06',
                    '工业智能' : '9F07',
                    '电子信息类（工学）' : '0100',
                    '电子信息科学与技术' : '0107',
                    '微电子科学与工程' : '0120',
                    '光电信息科学与工程' : '0121',
                    '信息工程' : '0122',
                    '水声工程' : '0123',
                    '医学信息工程' : '0124',
                    '电磁场与无线技术' : '0125',
                    '电波传播与天线' : '0126',
                    '电信工程及管理' : '0127',
                    '应用电子技术教育' : '0128',
                    '人工智能' : '0129',
                    '海洋信息工程' : '0130',
                    '电子信息工程' : '0131',
                    '电子科学与技术' : '0132',
                    '集成电路设计与集成系统' : '0133',
                    '广播电视工程' : '0135',
                    '柔性电子学' : '0136',
                    '智能测控工程' : '0137',
                    '通信工程' : '0152',
                    '电子封装技术' : '0153',
                    '计算机类（工学）' : '3700',
                    '计算机科学与技术' : '3701',
                    '软件工程' : '3706',
                    '网络工程' : '3710',
                    '物联网工程' : '3711',
                    '数字媒体技术' : '3712',
                    '智能科学与技术' : '3713',
                    '电子与计算机工程' : '3714',
                    '数据科学与大数据技术' : '3715',
                    '网络空间安全' : '3716',
                    '新媒体技术' : '3717',
                    '电影制作' : '3718',
                    '保密技术' : '3719',
                    '服务科学与工程' : '3720',
                    '虚拟现实技术' : '3721',
                    '区块链工程' : '3722',
                    '密码科学与技术' : '3723',
                    '信息安全' : '3746',
                    '机械类' : '0500',
                    '机械设计制造及其自动化' : '0501',
                    '材料成型及控制工程' : '0502',
                    '工业设计' : '0503',
                    '过程装备与控制工程' : '0504',
                    '微机电系统工程' : '0511',
                    '车辆工程' : '0512',
                    '汽车服务工程' : '0513',
                    '机械工程' : '0514',
                    '机械工艺技术' : '0515',
                    '机电技术教育' : '0516',
                    '汽车维修工程教育' : '0517',
                    '智能制造工程' : '0518',
                    '智能车辆工程' : '0519',
                    '仿生科学与工程' : '0520',
                    '新能源汽车工程' : '0521',
                    '增材制造工程' : '0522',
                    '智能交互设计' : '0523',
                    '应急装备技术与工程' : '0524',
                    '建筑类' : '0600',
                    '建筑学' : '0601',
                    '历史建筑保护工程' : '0613',
                    '城乡规划' : '0615',
                    '风景园林' : '0616',
                    '人居环境科学与技术' : '0617',
                    '城市设计' : '0618',
                    '材料类' : '1900',
                    '冶金工程' : '1901',
                    '金属材料工程' : '1902',
                    '无机非金属材料工程' : '1903',
                    '高分子材料与工程' : '1904',
                    '材料物理' : '1905',
                    '材料化学' : '1906',
                    '材料科学与工程' : '1907',
                    '复合材料与工程' : '1910',
                    '粉体材料科学与工程' : '1911',
                    '宝石及材料工艺学' : '1912',
                    '焊接技术与工程' : '1913',
                    '功能材料' : '1914',
                    '纳米材料与技术' : '1915',
                    '新能源材料与器件' : '1916',
                    '材料设计科学与工程' : '1917',
                    '复合材料成型工程' : '1918',
                    '仪器类' : '2100',
                    '测控技术与仪器' : '2101',
                    '精密仪器' : '2102',
                    '能源动力类' : '2200',
                    '能源与动力工程' : '2210',
                    '能源与环境系统工程' : '2211',
                    '新能源科学与工程' : '2212',
                    '储能科学与工程' : '2213',
                    '水利类' : '2300',
                    '水利水电工程' : '2301',
                    '水文与水资源工程' : '2302',
                    '港口航道与海岸工程' : '2303',
                    '水务工程' : '2304',
                    '测绘类' : '2400',
                    '测绘工程' : '2401',
                    '遥感科学与技术' : '2402',
                    '导航工程' : '2404',
                    '地理国情监测' : '2405',
                    '化工与制药类' : '2500',
                    '制药工程' : '2501',
                    '化学工程与工艺' : '2502',
                    '资源循环科学与工程' : '2503',
                    '能源化学工程' : '2504',
                    '化学工程与工业生物工程' : '2505',
                    '化工安全工程' : '2506',
                    '涂料工程' : '2507',
                    '交通运输类' : '2600',
                    '交通运输' : '2601',
                    '交通工程' : '2602',
                    '飞行技术' : '2604',
                    '航海技术' : '2605',
                    '轮机工程' : '2606',
                    '交通设备与控制工程' : '2610',
                    '救助与打捞工程' : '2611',
                    '船舶电子电气工程' : '2612',
                    '轨道交通电气与控制' : '2613',
                    '邮轮工程与管理' : '2614',
                    '海洋工程类' : '2700',
                    '船舶与海洋工程' : '2701',
                    '海洋工程与技术' : '2707',
                    '海洋资源开发技术' : '2708',
                    '航空航天类' : '2900',
                    '飞行器设计与工程' : '2901',
                    '飞行器动力工程' : '2902',
                    '飞行器制造工程' : '2903',
                    '飞行器环境与生命保障工程' : '2904',
                    '航空航天工程' : '2905',
                    '飞行器质量与可靠性' : '2906',
                    '飞行器适航技术' : '2907',
                    '飞行器控制与信息工程' : '2908',
                    '无人驾驶航空器系统工程' : '2909',
                    '轻工类' : '9300',
                    '轻化工程' : '9301',
                    '包装工程' : '9302',
                    '印刷工程' : '9303',
                    '香料香精技术与工程' : '9304',
                    '纺织类' : 'A000',
                    '纺织工程' : 'A001',
                    '服装设计与工程' : 'A002',
                    '非织造材料与工程' : 'A003',
                    '服装设计与工艺教育' : 'A004',
                    '食品科学与工程类' : 'A100',
                    '食品科学与工程' : 'A101',
                    '食品质量与安全' : 'A102',
                    '粮食工程' : 'A103',
                    '乳品工程' : 'A104',
                    '酿酒工程' : 'A105',
                    '葡萄与葡萄酒工程' : 'A106',
                    '食品营养与检验教育' : 'A107',
                    '烹饪与营养教育' : 'A108',
                    '食品安全与检测' : 'A109',
                    '食品营养与健康' : 'A110',
                    '食用菌科学与工程' : 'A111',
                    '兵器类' : '3000',
                    '探测制导与控制技术' : '3002',
                    '弹药工程与爆炸技术' : '3003',
                    '信息对抗技术' : '3006',
                    '武器系统与工程' : '3007',
                    '武器发射工程' : '3008',
                    '特种能源技术与工程' : '3009',
                    '装甲车辆工程' : '3010',
                    '公安技术类' : '3200',
                    '刑事科学技术' : '3202',
                    '消防工程' : '3203',
                    '交通管理工程' : '3204',
                    '安全防范工程' : '3205',
                    '公安视听技术' : '3206',
                    '抢险救援指挥与技术' : '3207',
                    '火灾勘查' : '3208',
                    '网络安全与执法' : '3209',
                    '核生化消防' : '3210',
                    '海警舰艇指挥与技术' : '3211',
                    '数据警务技术' : '3212',
                    '生物医学工程类' : '4100',
                    '生物医学工程' : '4101',
                    '假肢矫形工程' : '4102',
                    '临床工程技术' : '4103',
                    '土木类' : '4300',
                    '土木工程' : '4301',
                    '给排水科学与工程' : '4303',
                    '建筑环境与能源应用工程' : '4304',
                    '建筑电气与智能化' : '4305',
                    '城市地下空间工程' : '4306',
                    '道路桥梁与渡河工程' : '4307',
                    '铁道工程' : '4308',
                    '智能建造' : '4309',
                    '土木、水利与海洋工程' : '4310',
                    '土木、水利与交通工程' : '4311',
                    '核工程类' : 'A200',
                    '核工程与核技术' : 'A201',
                    '辐射防护与核安全' : 'A202',
                    '工程物理' : 'A203',
                    '农业工程类' : 'A300',
                    '农业工程' : 'A301',
                    '农业机械化及其自动化' : 'A302',
                    '农业电气化' : 'A303',
                    '农业建筑环境与能源工程' : 'A304',
                    '农业水利工程' : 'A305',
                    '土地整治工程' : 'A306',
                    '林业工程类' : 'A400',
                    '森林工程' : 'A401',
                    '木材科学与工程' : 'A402',
                    '林产化工' : 'A403',
                    '安全科学与工程类' : 'A500',
                    '安全工程' : 'A501',
                    '应急技术与管理' : 'A502',
                    '生物工程类' : 'A600',
                    '生物制药' : 'A601',
                    '合成生物学' : 'A602',
                    '地质类（工学）' : '8900',
                    '地质工程' : '8910',
                    '勘查技术与工程' : '8911',
                    '资源勘查工程' : '8912',
                    '地下水科学与工程' : '8913',
                    '环境科学与工程类' : '2000',
                    '环境科学' : '2001',
                    '环境工程' : '2002',
                    '环境科学与工程' : '2007',
                    '环境生态工程' : '2008',
                    '环保设备工程' : '2009',
                    '资源环境科学' : '2010',
                    '矿业类' : '4500',
                    '采矿工程' : '4501',
                    '矿物加工工程' : '4502',
                    '矿物资源工程' : '4503',
                    '海洋油气工程' : '4504',
                    '石油工程' : '4506',
                    '智能采矿工程' : '4508',
                    '力学类' : '1800',
                    '工程力学' : '1803',
                    '法学类' : '0900',
                    '法学' : '0901',
                    '知识产权' : '0912',
                    '监狱学' : '0913',
                    '信用风险管理与法律防控' : '0914',
                    '国际经贸规则' : '0915',
                    '司法警察学' : '0916',
                    '政治学类' : '4600',
                    '政治学与行政学' : '4602',
                    '国际政治' : '4604',
                    '外交学' : '4605',
                    '国际事务与国际关系' : '4606',
                    '政治学、经济学与哲学' : '4607',
                    '社会学类' : '4700',
                    '社会学' : '4701',
                    '社会工作' : '4702',
                    '人类学' : '4703',
                    '女性学' : '4704',
                    '家政学' : '4705',
                    '老年学' : '4706',
                    '马克思主义理论类' : 'B900',
                    '科学社会主义' : 'B901',
                    '中国共产党历史' : 'B902',
                    '思想政治教育' : 'B903',
                    '公安学类' : '4800',
                    '治安学' : '4802',
                    '边防管理' : '4804',
                    '禁毒学' : '4805',
                    '警犬技术' : '4806',
                    '边防指挥' : '4808',
                    '消防指挥' : '4809',
                    '警卫学' : '4810',
                    '公安情报学' : '4811',
                    '犯罪学' : '4812',
                    '公安管理学' : '4813',
                    '涉外警务' : '4814',
                    '国内安全保卫' : '4815',
                    '警务指挥与战术' : '4816',
                    '技术侦查学' : '4817',
                    '海警执法' : '4818',
                    '公安政治工作' : '4819',
                    '移民管理' : '4820',
                    '出入境管理' : '4821',
                    '反恐警务' : '4822',
                    '消防政治工作' : '4823',
                    '经济犯罪侦査' : '4824',
                    '民族学类' : '1C00',
                    '历史学类' : '1300',
                    '历史学' : '1301',
                    '考古学' : '1302',
                    '世界史' : '1304',
                    '文物与博物馆学' : '1305',
                    '文物保护技术' : '1306',
                    '外国语言与外国历史' : '1307',
                    '文化遗产' : '1308',
                    '数学类' : '1400',
                    '数学与应用数学' : '1401',
                    '信息与计算科学' : '1402',
                    '数理基础科学' : '1403',
                    '物理学类' : '1500',
                    '物理学' : '1501',
                    '应用物理学' : '1502',
                    '声学' : '1503',
                    '核物理' : '1505',
                    '量子信息科学' : '1506',
                    '化学类' : '1600',
                    '化学' : '1601',
                    '应用化学' : '1602',
                    '化学生物学' : '1612',
                    '分子科学与工程' : '1613',
                    '能源化学' : '1614',
                    '生物科学类' : '3100',
                    '生物科学' : '3103',
                    '生物信息学' : '3104',
                    '整合科学' : '3105',
                    '神经科学' : '3106',
                    '生物技术' : '3107',
                    '地质学类' : '1700',
                    '地质学' : '1702',
                    '地球化学' : '1710',
                    '地球信息科学与技术' : '1732',
                    '地理科学类' : '5200',
                    '地理科学' : '5201',
                    '自然地理与资源环境' : '5202',
                    '人文地理与城乡规划' : '5203',
                    '地理信息科学' : '5204',
                    '天文学类' : '5300',
                    '大气科学类' : '4F00',
                    '气象技术与工程' : '4F01',
                    '大气科学' : '4F02',
                    '心理学类' : '4000',
                    '心理学' : '4001',
                    '海洋科学类' : 'BA00',
                    '海洋科学' : 'BA01',
                    '海洋技术' : 'BA02',
                    '海洋资源与环境' : 'BA03',
                    '统计学类' : 'BC00',
                    '应用统计学' : 'BC01',
                    '地球物理学类' : 'BB00',
                    '地球物理学' : 'BB01',
                    '空间科学与技术' : 'BB02',
                    '教育学类' : '0800',
                    '教育学' : '0801',
                    '学前教育' : '0803',
                    '特殊教育' : '0805',
                    '教育技术学' : '0806',
                    '科学教育' : '0807',
                    '人文教育' : '0808',
                    '艺术教育' : '0809',
                    '小学教育' : '0810',
                    '华文教育' : '0811',
                    '教育康复学' : '0812',
                    '卫生教育' : '0813',
                    '认知科学与技术' : '0814',
                    '体育学类' : '4900',
                    '运动人体科学' : '4901',
                    '运动康复' : '4902',
                    '休闲体育' : '4903',
                    '体能训练' : '4904',
                    '冰雪运动' : '4905',
                    '电子竞技运动与管理' : '4906',
                    '智能体育工程' : '4907',
                    '体育旅游' : '4908',
                    '运动能力开发' : '4909',
                    '运动训练' : '4910',
                    '社会体育指导与管理' : '4911',
                    '武术与民族传统体育' : '4912',
                    '基础医学类' : '9400',
                    '基础医学' : '9401',
                    '生物医学' : '9402',
                    '临床医学类' : 'AD00',
                    '临床医学' : 'AD01',
                    '麻醉学' : 'AD02',
                    '医学影像学' : 'AD03',
                    '眼视光医学' : 'AD04',
                    '精神医学' : 'AD05',
                    '放射医学' : 'AD06',
                    '口腔医学类' : 'AE00',
                    '公共卫生与预防医学类' : 'AF00',
                    '运动与公共健康' : 'AF01',
                    '预防医学' : 'AF02',
                    '食品卫生与营养学' : 'AF03',
                    '妇幼保健医学' : 'AF04',
                    '卫生监督' : 'AF05',
                    '中医学类' : 'B000',
                    '中医学' : 'B001',
                    '针灸推拿学' : 'B002',
                    '藏医学' : 'B003',
                    '蒙医学' : 'B004',
                    '维医学' : 'B005',
                    '壮医学' : 'B006',
                    '哈医学' : 'B007',
                    '傣医学' : 'B008',
                    '回医学' : 'B009',
                    '中医康复学' : 'B010',
                    '中医养生学' : 'B011',
                    '中医儿科学' : 'B012',
                    '中西医结合类' : 'B100',
                    '药学类' : '5100',
                    '药学' : '5101',
                    '药物制剂' : '5103',
                    '临床药学' : '5104',
                    '药事管理' : '5105',
                    '药物分析' : '5106',
                    '药物化学' : '5107',
                    '海洋药学' : '5108',
                    '中药学类' : 'B200',
                    '中药学' : 'B201',
                    '中药资源与开发' : 'B202',
                    '藏药学' : 'B203',
                    '蒙药学' : 'B204',
                    '中药制药' : 'B205',
                    '医学技术类（医学）' : '5000',
                    '眼视光学' : '5003',
                    '医学检验技术' : '5008',
                    '医学实验技术' : '5009',
                    '医学影像技术' : '5010',
                    '康复治疗学' : '5011',
                    '口腔医学技术' : '5012',
                    '卫生检验与检疫' : '5013',
                    '听力与言语康复学' : '5014',
                    '康复物理治疗' : '5015',
                    '康复作业治疗' : '5016',
                    '智能医学工程' : '5017',
                    '生物医药数据科学' : '5018',
                    '法医学类' : 'B300',
                    '护理学类' : 'B400',
                    '护理学' : 'B401',
                    '植物生产类' : '9100',
                    '生物农药科学与工程' : '9101',
                    '农学' : '9102',
                    '园艺' : '9103',
                    '植物保护' : '9104',
                    '植物科学与技术' : '9105',
                    '种子科学与工程' : '9106',
                    '设施农业科学与工程' : '9107',
                    '茶学' : '9108',
                    '烟草' : '9109',
                    '应用生物科学' : '9110',
                    '农艺教育' : '9111',
                    '园艺教育' : '9112',
                    '智慧农业' : '9113',
                    '菌物科学与工程' : '9114',
                    '自然保护与环境生态类' : 'A700',
                    '土地科学与技术' : 'A701',
                    '农业资源与环境' : 'A702',
                    '野生动物与自然保护区管理' : 'A703',
                    '水土保持与荒漠化防治' : 'A704',
                    '动物生产类' : 'A800',
                    '饲料工程' : 'A801',
                    '智慧牧业科学与工程' : 'A802',
                    '动物科学' : 'A803',
                    '蚕学' : 'A804',
                    '蜂学' : 'A805',
                    '经济动物学' : 'A806',
                    '动物医学类' : 'A900',
                    '兽医公共卫生' : 'A901',
                    '动物医学' : 'A902',
                    '动物药学' : 'A903',
                    '动植物检疫' : 'A904',
                    '实验动物学' : 'A905',
                    '林学类' : 'AA00',
                    '林学' : 'AA01',
                    '园林' : 'AA02',
                    '森林保护' : 'AA03',
                    '水产类' : 'AB00',
                    '水产养殖学' : 'AB01',
                    '海洋渔业科学与技术' : 'AB02',
                    '水族科学与技术' : 'AB03',
                    '草学类' : 'AC00',
                    '草业科学' : 'AC01',
                    '音乐与舞蹈学类' : '9200',
                    '音乐教育' : '9201',
                    '音乐表演' : '9202',
                    '音乐学' : '9203',
                    '作曲与作曲技术理论' : '9204',
                    '舞蹈表演' : '9205',
                    '舞蹈学' : '9206',
                    '舞蹈编导' : '9207',
                    '舞蹈教育' : '9208',
                    '航空服务艺术与管理' : '9209',
                    '流行音乐' : '9210',
                    '音乐治疗' : '9211',
                    '艺术学理论类' : 'B500',
                    '非物质文化遗产保护' : 'B501',
                    '艺术史论' : 'B502',
                    '戏剧与影视学类' : 'B600',
                    '表演' : 'B601',
                    '戏剧学' : 'B602',
                    '电影学' : 'B603',
                    '戏剧影视文学' : 'B604',
                    '广播电视编导' : 'B605',
                    '戏剧影视导演' : 'B606',
                    '戏剧影视美术设计' : 'B607',
                    '录音艺术' : 'B608',
                    '播音与主持艺术' : 'B609',
                    '动画' : 'B610',
                    '影视摄影与制作' : 'B611',
                    '影视技术' : 'B612',
                    '美术学类' : 'B700',
                    '纤维艺术' : 'B701',
                    '美术学' : 'B702',
                    '绘画' : 'B703',
                    '雕塑' : 'B704',
                    '摄影' : 'B705',
                    '书法学' : 'B706',
                    '中国画' : 'B707',
                    '实验艺术' : 'B708',
                    '跨媒体艺术' : 'B709',
                    '文物保护与修复' : 'B710',
                    '设计学类' : 'B800',
                    '艺术设计学' : 'B801',
                    '视觉传达设计' : 'B802',
                    '环境设计' : 'B803',
                    '产品设计' : 'B804',
                    '服装与服饰设计' : 'B805',
                    '公共艺术' : 'B806',
                    '工艺美术' : 'B807',
                    '数字媒体艺术' : 'B808',
                    '艺术与科技' : 'B809',
                    '陶瓷艺术设计' : 'B810',
                    '新媒体艺术' : 'B811',
                    '财务会计类' : '0A00',
                    '大数据与财务管理' : '0A01',
                    '大数据与会计' : '0A02',
                    '大数据与审计' : '0A03',
                    '财政税务类' : '0B00',
                    '财税大数据应用' : '0B01',
                    '政府采购管理' : '0B02',
                    '电子商务类（财经商贸大类）' : '9900',
                    '农村电子商务' : '9901',
                    '全媒体电商运营' : '9902',
                    '商务数据分析与应用' : '9903',
                    '网络营销与直播电商' : '9904',
                    '工商管理类（财经商贸大类）' : 'C000',
                    '工商企业管理' : 'C001',
                    '商务管理' : 'C002',
                    '连锁经营与管理' : 'C003',
                    '企业数字化管理' : 'C004',
                    '金融类' : '0C00',
                    '保险' : '0C01',
                    '保险实务' : '0C02',
                    '财富管理' : '0C03',
                    '金融服务与管理' : '0C04',
                    '金融管理' : '0C05',
                    '金融科技应用' : '0C06',
                    '农村金融' : '0C07',
                    '证券实务' : '0C08',
                    '经济贸易类' : '0D00',
                    '服务外包' : '0D01',
                    '关务与外贸服务' : '0D02',
                    '统计类' : '0E00',
                    '市场调查与统计分析' : '0E01',
                    '统计与大数据分析' : '0E02',
                    '物流类' : '0F00',
                    '采购与供应管理' : '0F01',
                    '港口物流管理' : '0F02',
                    '工程物流管理' : '0F03',
                    '供应链运营' : '0F04',
                    '航空物流管理' : '0F05',
                    '冷链物流技术与管理' : '0F06',
                    '铁路物流管理' : '0F07',
                    '物流工程技术' : '0F08',
                    '现代物流管理' : '0F09',
                    '电子信息类（电子与信息大类）' : 'C200',
                    '电子产品检测技术' : 'C201',
                    '电子产品制造技术' : 'C202',
                    '电子信息工程技术' : 'C203',
                    '光电显示技术' : 'C204',
                    '光电信息工程技术' : 'C205',
                    '汽车智能技术' : 'C206',
                    '柔性电子技术' : 'C207',
                    '物联网工程技术' : 'C208',
                    '物联网应用技术' : 'C209',
                    '移动互联应用技术' : 'C210',
                    '应用电子技术' : 'C211',
                    '智能产品开发与应用' : 'C212',
                    '集成电路类' : '1A00',
                    '集成电路工程技术' : '1A01',
                    '集成电路技术' : '1A02',
                    '计算机类（电子与信息大类）' : 'C300',
                    '大数据工程技术' : 'C301',
                    '大数据技术' : 'C302',
                    '动漫制作技术' : 'C303',
                    '工业互联网技术' : 'C304',
                    '工业软件开发技术' : 'C305',
                    '计算机应用工程' : 'C306',
                    '计算机应用技术' : 'C307',
                    '密码技术应用' : 'C308',
                    '嵌入式技术' : 'C309',
                    '嵌入式技术应用' : 'C310',
                    '区块链技术' : 'C311',
                    '区块链技术应用' : 'C312',
                    '人工智能工程技术' : 'C313',
                    '人工智能技术应用' : 'C314',
                    '软件工程技术' : 'C315',
                    '软件技术' : 'C316',
                    '网络工程技术' : 'C317',
                    '信息安全技术应用' : 'C318',
                    '信息安全与管理' : 'C319',
                    '虚拟现实技术应用' : 'C320',
                    '移动应用开发' : 'C321',
                    '云计算技术' : 'C322',
                    '云计算技术应用' : 'C323',
                    '通信类' : '1B00',
                    '电信服务与管理' : '1B01',
                    '通信工程设计与监理' : '1B02',
                    '通信软件技术' : '1B03',
                    '通信系统运行管理' : '1B04',
                    '网络规划与优化技术' : '1B05',
                    '卫星通信与导航技术' : '1B06',
                    '现代通信工程' : '1B07',
                    '现代通信技术' : '1B08',
                    '现代移动通信技术' : '1B09',
                    '安全防范类' : '1E00',
                    '安全保卫管理' : '1E01',
                    '安全防范技术' : '1E02',
                    '国际安保服务与管理' : '1E03',
                    '智能安防运营管理' : '1E04',
                    '法律实务类' : '1F00',
                    '法律' : '1F01',
                    '法律事务' : '1F02',
                    '法律文秘' : '1F03',
                    '法律执行类' : '2A00',
                    '民事执行' : '2A01',
                    '司法警务' : '2A02',
                    '司法警务管理' : '2A03',
                    '刑事矫正与管理' : '2A04',
                    '刑事执行' : '2A05',
                    '行政执行' : '2A06',
                    '公安管理类' : '2B00',
                    '道路交通管理' : '2B01',
                    '特警' : '2B02',
                    '司法技术类' : '2C00',
                    '戒毒矫治技术' : '2C01',
                    '司法鉴定技术' : '2C02',
                    '司法信息安全' : '2C03',
                    '司法信息技术' : '2C04',
                    '刑事侦查技术' : '2C05',
                    '智慧司法技术与应用' : '2C06',
                    '侦查类' : '2D00',
                    '禁毒' : '2D01',
                    '刑事侦查' : '2D02',
                    '政治安全保卫' : '2D03',
                    '公共服务类' : '2E00',
                    '殡葬设备维护技术' : '2E01',
                    '婚庆服务与管理' : '2E02',
                    '陵园服务与管理' : '2E03',
                    '社区康复' : '2E04',
                    '现代殡葬技术与管理' : '2E05',
                    '现代家政服务与管理' : '2E06',
                    '现代家政管理' : '2E07',
                    '智慧健康养老服务与管理' : '2E08',
                    '公共管理类（公共管理与服务大类）' : 'BF00',
                    '标准化技术' : 'BF01',
                    '公共事务管理' : 'BF02',
                    '民政服务与管理' : 'BF03',
                    '民政管理' : 'BF04',
                    '外事实务' : 'BF05',
                    '网络舆情监测' : 'BF06',
                    '知识产权管理' : 'BF07',
                    '质量管理与认证' : 'BF08',
                    '公共事业类' : '2F00',
                    '党务工作' : '2F01',
                    '公共关系' : '2F02',
                    '公益慈善事业管理' : '2F03',
                    '青少年工作与管理' : '2F04',
                    '社区管理与服务' : '2F05',
                    '文秘类' : '3A00',
                    '城市轨道交通类' : '3B00',
                    '城市轨道车辆应用技术' : '3B01',
                    '城市轨道交通工程技术' : '3B02',
                    '城市轨道交通供配电技术' : '3B03',
                    '城市轨道交通机电技术' : '3B04',
                    '城市轨道交通设备与控制技术' : '3B05',
                    '城市轨道交通通信信号技术' : '3B06',
                    '城市轨道交通信号与控制技术' : '3B07',
                    '城市轨道交通运营管理' : '3B08',
                    '道路运输类' : '3C00',
                    '道路工程检测技术' : '3C01',
                    '道路工程造价' : '3C02',
                    '道路机械化施工技术' : '3C03',
                    '道路养护与管理' : '3C04',
                    '道路与桥梁工程技术' : '3C05',
                    '道路运输管理' : '3C06',
                    '交通运营管理' : '3C07',
                    '汽车服务工程技术' : '3C08',
                    '汽车技术服务与营销' : '3C09',
                    '汽车检测与维修技术' : '3C10',
                    '新能源汽车检测与维修技术' : '3C11',
                    '智能工程机械运用技术' : '3C12',
                    '智能交通管理' : '3C13',
                    '智能交通技术' : '3C14',
                    '管道运输类' : '3D00',
                    '管道工程技术' : '3D01',
                    '航空运输类' : '3E00',
                    '定翼机驾驶技术' : '3E01',
                    '飞机部件修理' : '3E02',
                    '飞机电子设备维修' : '3E03',
                    '飞机机电设备维修' : '3E04',
                    '飞机结构修理' : '3E05',
                    '航空地面设备维修' : '3E06',
                    '航空机电设备维修技术' : '3E07',
                    '航空油料' : '3E08',
                    '机场场务技术与管理' : '3E09',
                    '机场运行服务与管理' : '3E10',
                    '空中乘务' : '3E11',
                    '民航安全技术管理' : '3E12',
                    '民航空中安全保卫' : '3E13',
                    '民航通信技术' : '3E14',
                    '民航运输服务' : '3E15',
                    '民航运输服务与管理' : '3E16',
                    '通用航空航务技术' : '3E17',
                    '通用航空器维修' : '3E18',
                    '直升机驾驶技术' : '3E19',
                    '水上运输类' : '3F00',
                    '船舶电子电气技术' : '3F01',
                    '船舶检验' : '3F02',
                    '港口机械与智能控制' : '3F03',
                    '港口与航道工程技术' : '3F04',
                    '港口智能工程技术' : '3F05',
                    '国际邮轮乘务管理' : '3F06',
                    '国际邮轮运营管理' : '3F07',
                    '集装箱运输管理' : '3F08',
                    '轮机工程技术' : '3F09',
                    '水路运输安全管理' : '3F10',
                    '水路运输与海事管理' : '3F11',
                    '铁道运输类' : '4A00',
                    '动车组检修技术' : '4A01',
                    '高速铁路动车组技术' : '4A02',
                    '高速铁路工程' : '4A03',
                    '高速铁路客运服务' : '4A04',
                    '高速铁路施工与维护' : '4A05',
                    '高速铁路信号控制技术' : '4A06',
                    '高速铁路运营管理' : '4A07',
                    '高速铁路综合维修技术' : '4A08',
                    '铁道车辆技术' : '4A09',
                    '铁道工程技术' : '4A10',
                    '铁道供电技术' : '4A11',
                    '铁道机车运用与维护' : '4A12',
                    '铁道机车智能运用技术' : '4A13',
                    '铁道交通运营管理' : '4A14',
                    '铁道桥梁隧道工程技术' : '4A15',
                    '铁道通信与信息化技术' : '4A16',
                    '铁道信号自动控制' : '4A17',
                    '邮政类' : '4B00',
                    '邮政快递管理' : '4B01',
                    '邮政快递运营管理' : '4B02',
                    '邮政快递智能技术' : '4B03',
                    '教育类' : '4C00',
                    '美术教育' : '4C01',
                    '现代教育技术' : '4C02',
                    '小学道德与法治教育' : '4C03',
                    '小学科学教育' : '4C04',
                    '小学数学教育' : '4C05',
                    '小学英语教育' : '4C06',
                    '小学语文教育' : '4C07',
                    '心理健康教育' : '4C08',
                    '体育类' : '4D00',
                    '冰雪设施运维与管理' : '4D01',
                    '冰雪运动与管理' : '4D02',
                    '电子竞技技术与管理' : '4D03',
                    '高尔夫球运动与管理' : '4D04',
                    '健身指导与管理' : '4D05',
                    '民族传统体育' : '4D06',
                    '社会体育' : '4D07',
                    '体育保健与康复' : '4D08',
                    '体育艺术表演' : '4D09',
                    '体育运营与管理' : '4D10',
                    '运动防护' : '4D11',
                    '运动健康指导' : '4D12',
                    '语言类' : '4E00',
                    '旅游日语' : '4E01',
                    '旅游英语' : '4E02',
                    '商务日语' : '4E03',
                    '应用阿拉伯语' : '4E04',
                    '应用俄语' : '4E05',
                    '应用法语' : '4E06',
                    '应用韩语' : '4E07',
                    '应用日语' : '4E08',
                    '应用泰语' : '4E09',
                    '应用西班牙语' : '4E10',
                    '应用英语' : '4E11',
                    '应用越南语' : '4E12',
                    '中文' : '4E13',
                    '中文国际教育' : '4E14',
                    '应用德语' : '4E15',
                    '餐饮类' : '5400',
                    '餐饮智能管理' : '5401',
                    '烹饪工艺与营养' : '5402',
                    '烹饪与餐饮管理' : '5403',
                    '西式烹饪工艺' : '5404',
                    '营养配餐' : '5405',
                    '旅游类' : '5500',
                    '茶艺与茶文化' : '5501',
                    '导游' : '5502',
                    '定制旅行管理与服务' : '5503',
                    '会展策划与管理' : '5504',
                    '酒店管理与数字化运营' : '5505',
                    '旅行社经营与管理' : '5506',
                    '旅游规划与设计' : '5507',
                    '民宿管理与运营' : '5508',
                    '葡萄酒文化与营销' : '5509',
                    '休闲服务与管理' : '5510',
                    '研学旅行管理与服务' : '5511',
                    '智慧景区开发与管理' : '5512',
                    '电力技术类' : '5600',
                    '电力客户服务与管理' : '5601',
                    '电力系统继电保护技术' : '5602',
                    '电力系统自动化技术' : '5603',
                    '发电厂及电力系统' : '5604',
                    '分布式发电与智能微电网技术' : '5605',
                    '供用电技术' : '5606',
                    '机场电工技术' : '5607',
                    '农业电气化技术' : '5608',
                    '输配电工程技术' : '5609',
                    '水电站机电设备与自动化' : '5610',
                    '水电站与电力网技术' : '5611',
                    '智能电网工程技术' : '5612',
                    '非金属材料类' : '5700',
                    '材料工程技术' : '5701',
                    '非金属矿物材料技术' : '5702',
                    '复合材料智能制造技术' : '5703',
                    '高分子材料工程技术' : '5704',
                    '高分子材料智能制造技术' : '5705',
                    '光伏材料制备技术' : '5706',
                    '硅材料制备技术' : '5707',
                    '航空复合材料成型与加工技术' : '5708',
                    '炭材料工程技术' : '5709',
                    '橡胶智能制造技术' : '5710',
                    '黑色金属材料类' : '5800',
                    '钢铁冶金设备维护' : '5801',
                    '钢铁智能冶金技术' : '5802',
                    '金属材料检测技术' : '5803',
                    '建筑材料类' : '5900',
                    '建筑材料工程技术' : '5901',
                    '建筑材料检测技术' : '5902',
                    '建筑材料智能制造' : '5903',
                    '建筑装饰材料技术' : '5904',
                    '新型建筑材料技术' : '5905',
                    '热能与发电工程类' : '5A00',
                    '城市热能应用技术' : '5A01',
                    '地热开发技术' : '5A02',
                    '电厂化学与环保技术' : '5A03',
                    '发电运行技术' : '5A04',
                    '核电站动力设备运行与维护' : '5A05',
                    '热工自动化技术' : '5A06',
                    '热能动力工程技术' : '5A07',
                    '太阳能光热技术与应用' : '5A08',
                    '新能源发电工程类' : '5B00',
                    '风力发电工程技术' : '5B01',
                    '工业节能技术' : '5B02',
                    '光伏工程技术' : '5B03',
                    '节电技术与管理' : '5B04',
                    '氢能技术应用' : '5B05',
                    '生物质能应用技术' : '5B06',
                    '新能源材料应用技术' : '5B07',
                    '有色金属材料类' : '5C00',
                    '材料化冶金应用技术' : '5C01',
                    '储能材料工程技术' : '5C02',
                    '储能材料技术' : '5C03',
                    '金属精密成型技术' : '5C04',
                    '金属智能成型技术' : '5C05',
                    '金属智能加工技术' : '5C06',
                    '稀土材料技术' : '5C07',
                    '畜牧业类' : '5D00',
                    '蚕桑技术' : '5D01',
                    '宠物养护与驯导' : '5D02',
                    '宠物医疗' : '5D03',
                    '宠物医疗技术' : '5D04',
                    '畜牧兽医' : '5D05',
                    '畜禽智能化养殖' : '5D06',
                    '动物防疫与检疫' : '5D07',
                    '动物营养与饲料' : '5D08',
                    '特种动物养殖技术' : '5D09',
                    '现代畜牧' : '5D10',
                    '林业类' : '5E00',
                    '草业技术' : '5E01',
                    '花卉生产与花艺' : '5E02',
                    '经济林培育与利用' : '5E03',
                    '林草生态保护与修复' : '5E04',
                    '林业技术' : '5E05',
                    '林业信息技术应用' : '5E06',
                    '木业产品设计与制造' : '5E07',
                    '木业产品智能制造' : '5E08',
                    '木业智能装备应用技术' : '5E09',
                    '森林生态旅游与康养' : '5E10',
                    '野生动植物资源保护与利用' : '5E11',
                    '园林技术' : '5E12',
                    '智慧林业技术' : '5E13',
                    '自然保护地建设与管理' : '5E14',
                    '园林工程' : '5E15',
                    '农业类' : '3300',
                    '茶叶生产与加工技术' : '3351',
                    '绿色食品生产技术' : '3352',
                    '棉花加工与经营管理' : '3353',
                    '农产品加工与质量检测' : '3354',
                    '农产品流通与管理' : '3355',
                    '农村新型经济组织管理' : '3356',
                    '设施农业与装备' : '3357',
                    '设施园艺' : '3358',
                    '生态农业技术' : '3359',
                    '食用菌生产与加工技术' : '3360',
                    '饲草生产技术' : '3361',
                    '现代农业技术' : '3362',
                    '现代农业经营与管理' : '3363',
                    '现代农业装备应用技术' : '3364',
                    '现代种业技术' : '3365',
                    '休闲农业经营与管理' : '3366',
                    '烟草栽培与加工技术' : '3367',
                    '园艺技术' : '3368',
                    '植物保护与检疫技术' : '3369',
                    '智慧农业技术' : '3370',
                    '中草药栽培与加工技术' : '3371',
                    '种子生产与经营' : '3372',
                    '作物生产与经营管理' : '3373',
                    '作物生产与品质改良' : '3374',
                    '渔业类' : '5F00',
                    '海洋渔业技术' : '5F01',
                    '水产养殖技术' : '5F02',
                    '包装类' : '6000',
                    '包装策划与设计' : '6001',
                    '纺织服装类' : '6100',
                    '纺织材料与应用' : '6101',
                    '纺织机电技术' : '6102',
                    '纺织品检验与贸易' : '6103',
                    '纺织品设计' : '6104',
                    '服装工程技术' : '6105',
                    '服装设计与工艺' : '6106',
                    '皮革服装制作与工艺' : '6107',
                    '数字化染整技术' : '6108',
                    '丝绸技术' : '6109',
                    '现代纺织工程技术' : '6110',
                    '现代纺织技术' : '6111',
                    '现代非织造技术' : '6112',
                    '现代家用纺织品设计' : '6113',
                    '轻化工类' : '6200',
                    '表面精饰工艺' : '6201',
                    '化妆品工程技术' : '6202',
                    '化妆品技术' : '6203',
                    '家具设计与制造' : '6204',
                    '乐器制造与维护' : '6205',
                    '皮革加工技术' : '6206',
                    '皮具制作与工艺' : '6207',
                    '陶瓷制造技术与工艺' : '6208',
                    '现代造纸工程技术' : '6209',
                    '现代造纸技术' : '6210',
                    '香料香精技术与工艺' : '6211',
                    '鞋类设计与工艺' : '6212',
                    '印刷类' : '6300',
                    '数字印刷工程' : '6301',
                    '数字印刷技术' : '6302',
                    '印刷媒体技术' : '6303',
                    '印刷设备应用技术' : '6304',
                    '化工技术类' : '6400',
                    '分析检验技术' : '6401',
                    '高分子合成技术' : '6402',
                    '海洋化工技术' : '6403',
                    '化工智能制造工程技术' : '6404',
                    '化工智能制造技术' : '6405',
                    '化工装备技术' : '6406',
                    '化工自动化技术' : '6407',
                    '精细化工技术' : '6408',
                    '煤化工技术' : '6409',
                    '石油化工技术' : '6410',
                    '石油炼制技术' : '6411',
                    '涂装防护技术' : '6412',
                    '现代分析测试技术' : '6413',
                    '现代精细化工技术' : '6414',
                    '烟花爆竹技术与管理' : '6415',
                    '生物技术类' : '6500',
                    '合成生物技术' : '6501',
                    '化工生物技术' : '6502',
                    '绿色生物制造技术' : '6503',
                    '农业生物技术' : '6504',
                    '生物产品检验检疫' : '6505',
                    '生物检验检测技术' : '6506',
                    '生物信息技术' : '6507',
                    '食品生物技术' : '6508',
                    '粮食类' : '6600',
                    '粮食储运与质量安全' : '6601',
                    '粮食工程技术与管理' : '6602',
                    '食品类' : '6700',
                    '酿酒技术' : '6701',
                    '食品工程技术' : '6702',
                    '食品检验检测技术' : '6703',
                    '食品智能加工技术' : '6704',
                    '药品与医疗器械类' : '6800',
                    '保健食品质量与管理' : '6801',
                    '化学制药技术' : '6802',
                    '化妆品经营与管理' : '6803',
                    '化妆品质量与安全' : '6804',
                    '康复工程技术' : '6805',
                    '生物制药技术' : '6806',
                    '食品药品监督管理' : '6807',
                    '兽药制药技术' : '6808',
                    '药品经营与管理' : '6809',
                    '药品生产技术' : '6810',
                    '药品质量管理' : '6811',
                    '药品质量与安全' : '6812',
                    '药事服务与管理' : '6813',
                    '药物制剂技术' : '6814',
                    '医疗器械工程技术' : '6815',
                    '医疗器械经营与服务' : '6816',
                    '医疗器械维护与管理' : '6817',
                    '医用材料与应用' : '6818',
                    '医用电子仪器技术' : '6819',
                    '制药工程技术' : '6820',
                    '制药设备应用技术' : '6821',
                    '水利工程与管理类' : '6900',
                    '机电排灌工程技术' : '6901',
                    '水利工程' : '6902',
                    '水利水电工程技术' : '6903',
                    '水利水电工程智能管理' : '6904',
                    '水利水电建筑工程' : '6905',
                    '治河与港航工程' : '6906',
                    '治河与航道工程技术' : '6907',
                    '智慧水利工程' : '6908',
                    '智慧水利技术' : '6909',
                    '水利水电设备类' : '6A00',
                    '水电站设备安装与管理' : '6A01',
                    '水电站运行与智能管理' : '6A02',
                    '水利机电设备智能管理' : '6A03',
                    '水土保持与水环境类' : '6B00',
                    '生态水利工程' : '6B01',
                    '水环境工程' : '6B02',
                    '水环境智能监测与治理' : '6B03',
                    '水生态修复技术' : '6B04',
                    '水文水资源类' : '6C00',
                    '水文与水资源工程技术' : '6C01',
                    '水文与水资源技术' : '6C02',
                    '城乡规划与管理类' : '6D00',
                    '村镇建设与管理' : '6D01',
                    '房地产类' : '6E00',
                    '房地产投资与策划' : '6E01',
                    '房地产智能检测与估价' : '6E02',
                    '现代物业管理' : '6E03',
                    '建设工程管理类' : '6F00',
                    '建设工程管理' : '6F01',
                    '建设工程监理' : '6F02',
                    '建筑设备类' : '7000',
                    '工业设备安装工程技术' : '7001',
                    '建筑电气工程技术' : '7002',
                    '建筑电气与智能化工程' : '7003',
                    '建筑设备工程技术' : '7004',
                    '建筑消防技术' : '7005',
                    '建筑智能化工程技术' : '7006',
                    '供热通风与空调工程技术' : '7007',
                    '建筑设计类' : '7100',
                    '城市设计数字技术' : '7101',
                    '风景园林设计' : '7102',
                    '古建筑工程' : '7103',
                    '古建筑工程技术' : '7104',
                    '建筑动画技术' : '7105',
                    '建筑设计' : '7106',
                    '建筑室内设计' : '7107',
                    '建筑装饰工程' : '7108',
                    '建筑装饰工程技术' : '7109',
                    '园林工程技术' : '7110',
                    '市政工程类' : '7200',
                    '城市环境工程技术' : '7201',
                    '城市燃气工程技术' : '7202',
                    '城市设施智慧管理' : '7203',
                    '给排水工程技术' : '7204',
                    '市政工程' : '7205',
                    '市政工程技术' : '7206',
                    '土建施工类' : '7300',
                    '城市地下工程' : '7301',
                    '地下与隧道工程技术' : '7302',
                    '建筑钢结构工程技术' : '7303',
                    '建筑工程技术' : '7304',
                    '建筑智能检测与修复' : '7305',
                    '土木工程检测技术' : '7306',
                    '智能建造工程' : '7307',
                    '智能建造技术' : '7308',
                    '装配式建筑工程技术' : '7309',
                    '表演艺术类' : '7400',
                    '表演艺术' : '7401',
                    '钢琴伴奏' : '7402',
                    '钢琴调律' : '7403',
                    '歌舞表演' : '7404',
                    '国际标准舞' : '7405',
                    '曲艺表演' : '7406',
                    '时尚表演与传播' : '7407',
                    '舞蹈表演与编导' : '7408',
                    '舞台艺术设计' : '7409',
                    '舞台艺术设计与制作' : '7410',
                    '戏曲表演' : '7411',
                    '戏曲音乐' : '7412',
                    '现代流行音乐' : '7413',
                    '现代魔术设计与表演' : '7414',
                    '音乐传播' : '7415',
                    '音乐剧表演' : '7416',
                    '作曲技术' : '7417',
                    '戏剧影视表演' : '7418',
                    '民族文化艺术类' : '7500',
                    '民族表演艺术' : '7501',
                    '民族传统技艺' : '7502',
                    '民族服装与饰品' : '7503',
                    '民族美术' : '7504',
                    '文化服务类' : '7600',
                    '公共文化服务与管理' : '7601',
                    '石窟寺保护技术' : '7602',
                    '图书档案管理' : '7603',
                    '文化产业经营与管理' : '7604',
                    '文化创意与策划' : '7605',
                    '文物考古技术' : '7606',
                    '文物修复与保护' : '7607',
                    '艺术设计类' : '7700',
                    '包装艺术设计' : '7701',
                    '产品艺术设计' : '7702',
                    '刺绣设计与工艺' : '7703',
                    '雕刻艺术设计' : '7704',
                    '雕塑设计' : '7705',
                    '动漫设计' : '7706',
                    '服装陈列与展示设计' : '7707',
                    '工艺美术品设计' : '7708',
                    '公共艺术设计' : '7709',
                    '广告艺术设计' : '7710',
                    '环境艺术设计' : '7711',
                    '家具艺术设计' : '7712',
                    '美容美体艺术' : '7713',
                    '美术' : '7714',
                    '皮具艺术设计' : '7715',
                    '人物形象设计' : '7716',
                    '摄影与摄像艺术' : '7717',
                    '时尚品设计' : '7718',
                    '首饰设计与工艺' : '7719',
                    '书画艺术' : '7720',
                    '数字媒体艺术设计' : '7721',
                    '数字影像设计' : '7722',
                    '陶瓷设计与工艺' : '7723',
                    '艺术设计' : '7724',
                    '游戏创意设计' : '7725',
                    '游戏艺术设计' : '7726',
                    '玉器设计与工艺' : '7727',
                    '展示艺术设计' : '7728',
                    '广播影视类' : '7900',
                    '传播与策划' : '7901',
                    '广播影视节目制作' : '7902',
                    '录音技术与艺术' : '7903',
                    '全媒体广告策划与营销' : '7904',
                    '全媒体新闻采编与制作' : '7905',
                    '融媒体技术与运营' : '7906',
                    '摄影摄像技术' : '7907',
                    '数字动画' : '7908',
                    '数字广播电视技术' : '7909',
                    '网络直播与运营' : '7910',
                    '新闻采编与制作' : '7911',
                    '音像技术' : '7912',
                    '影视编导' : '7913',
                    '影视动画' : '7914',
                    '影视多媒体技术' : '7915',
                    '影视照明技术与艺术' : '7916',
                    '影视制片管理' : '7917',
                    '新闻出版类' : '7A00',
                    '出版策划与编辑' : '7A01',
                    '出版商务' : '7A02',
                    '数字媒体设备应用与管理' : '7A03',
                    '数字图文信息处理技术' : '7A04',
                    '公共卫生与卫生管理类' : '7B00',
                    '公共卫生管理' : '7B01',
                    '健康大数据管理与服务' : '7B02',
                    '卫生信息管理' : '7B03',
                    '职业病危害检测评价技术' : '7B04',
                    '护理类' : '7C00',
                    '护理' : '7C01',
                    '健康管理与促进类' : '7D00',
                    '健康管理' : '7D01',
                    '老年保健与管理' : '7D02',
                    '生殖健康管理' : '7D03',
                    '心理咨询' : '7D04',
                    '医学营养' : '7D05',
                    '医养照护与管理' : '7D06',
                    '婴幼儿发展与健康管理' : '7D07',
                    '康复治疗类' : '7E00',
                    '儿童康复治疗' : '7E01',
                    '康复辅助器具技术' : '7E02',
                    '康复治疗' : '7E03',
                    '康复治疗技术' : '7E04',
                    '言语听觉康复技术' : '7E05',
                    '眼视光类' : '7F00',
                    '视觉训练与康复' : '7F01',
                    '眼视光技术' : '7F02',
                    '医学技术类（医药卫生大类）' : 'BD00',
                    '放射治疗技术' : 'BD01',
                    '呼吸治疗技术' : 'BD02',
                    '卫生检验与检疫技术' : 'BD03',
                    '医学美容技术' : 'BD04',
                    '中医药类' : '8000',
                    '朝医学' : '8001',
                    '维药学' : '8002',
                    '药膳与食疗' : '8003',
                    '针灸推拿' : '8004',
                    '中药材生产与加工' : '8005',
                    '中医骨伤' : '8006',
                    '中医康复技术' : '8007',
                    '船舶与海洋工程装备类' : '8100',
                    '船舶电气工程技术' : '8101',
                    '船舶动力工程技术' : '8102',
                    '船舶工程技术' : '8103',
                    '船舶通信装备技术' : '8104',
                    '船舶涂装工程技术' : '8105',
                    '船舶舾装工程技术' : '8106',
                    '船舶智能焊接技术' : '8107',
                    '船舶智能制造技术' : '8108',
                    '海洋工程装备技术' : '8109',
                    '邮轮内装技术' : '8110',
                    '轨道装备类' : '8200',
                    '城市轨道交通车辆制造与维护' : '8201',
                    '高速铁路动车组制造与维护' : '8202',
                    '轨道交通车辆工程技术' : '8203',
                    '轨道交通工程机械制造与维护' : '8204',
                    '轨道交通通信信号设备制造与维护' : '8205',
                    '轨道交通智能控制装备技术' : '8206',
                    '航空装备类' : '8300',
                    '导弹维修技术' : '8301',
                    '飞机机载设备装配调试技术' : '8302',
                    '飞行器数字化制造技术' : '8303',
                    '飞行器数字化装配技术' : '8304',
                    '飞行器维修工程技术' : '8305',
                    '飞行器维修技术' : '8306',
                    '航空材料精密成型技术' : '8307',
                    '航空动力装置维修技术' : '8308',
                    '航空发动机维修技术' : '8309',
                    '航空发动机制造技术' : '8310',
                    '航空发动机装配调试技术' : '8311',
                    '航空智能制造技术' : '8312',
                    '航空装备表面处理技术' : '8313',
                    '无人机系统应用技术' : '8314',
                    '机电设备类' : '8400',
                    '电机与电器技术' : '8401',
                    '电梯工程技术' : '8402',
                    '机电设备技术' : '8403',
                    '新能源装备技术' : '8404',
                    '制冷与空调工程' : '8405',
                    '智能制造装备技术' : '8406',
                    '装备智能化技术' : '8407',
                    '机械设计制造类' : '8500',
                    '材料成型及控制技术' : '8501',
                    '电线电缆制造技术' : '8502',
                    '工业材料表面处理技术' : '8503',
                    '工业工程技术' : '8504',
                    '机械设计制造及自动化' : '8505',
                    '理化测试与质检技术' : '8506',
                    '内燃机制造与应用技术' : '8507',
                    '数控技术' : '8508',
                    '数字化设计与制造技术' : '8509',
                    '特种加工技术' : '8510',
                    '现代锻压技术' : '8511',
                    '现代铸造技术' : '8512',
                    '增材制造技术' : '8513',
                    '智能光电制造技术' : '8514',
                    '智能焊接技术' : '8515',
                    '智能制造工程技术' : '8516',
                    '模具设计与制造' : '8517',
                    '机械制造及自动化' : '8518',
                    '工业产品质量检测技术' : '8519',
                    '机械设计与制造' : '8520',
                    '汽车制造类' : '8600',
                    '汽车电子技术' : '8601',
                    '汽车工程技术' : '8602',
                    '汽车造型与改装技术' : '8603',
                    '汽车制造与试验技术' : '8604',
                    '新能源汽车工程技术' : '8605',
                    '新能源汽车技术' : '8606',
                    '智能网联汽车工程技术' : '8607',
                    '自动化类（装备制造大类）' : 'BE00',
                    '电气工程及自动化' : 'BE01',
                    '电气自动化技术' : 'BE02',
                    '工业过程自动化技术' : 'BE03',
                    '工业互联网工程' : 'BE04',
                    '工业互联网应用' : 'BE05',
                    '工业机器人技术' : 'BE06',
                    '工业自动化仪表技术' : 'BE07',
                    '机器人技术' : 'BE08',
                    '机械电子工程技术' : 'BE09',
                    '计量测试与应用技术' : 'BE10',
                    '现代测控工程技术' : 'BE11',
                    '液压与气动技术' : 'BE12',
                    '智能机电技术' : 'BE13',
                    '智能机器人技术' : 'BE14',
                    '智能控制技术' : 'BE15',
                    '自动化技术与应用' : 'BE16',
                    '安全类' : '8700',
                    '安全工程技术' : '8701',
                    '安全技术与管理' : '8702',
                    '安全智能监测技术' : '8703',
                    '工程安全评价与监理' : '8704',
                    '化工安全技术' : '8705',
                    '森林草原防火技术' : '8706',
                    '消防救援技术' : '8707',
                    '应急救援技术' : '8708',
                    '测绘地理信息类' : '8800',
                    '测绘地理信息技术' : '8801',
                    '测绘工程技术' : '8802',
                    '导航工程技术' : '8803',
                    '导航与位置服务' : '8804',
                    '地籍测绘与土地管理' : '8805',
                    '地理信息技术' : '8806',
                    '工程测量技术' : '8807',
                    '国土空间规划与测绘' : '8808',
                    '空间数字建模与应用技术' : '8809',
                    '矿山测量' : '8810',
                    '摄影测量与遥感技术' : '8811',
                    '地质类（资源环境与安全大类）' : '1D00',
                    '城市地质勘查' : '1D01',
                    '地球物理勘探技术' : '1D02',
                    '地质灾害调查与防治' : '1D03',
                    '工程地质勘查' : '1D04',
                    '环境地质工程' : '1D05',
                    '矿山地质' : '1D06',
                    '水文与工程地质' : '1D07',
                    '岩土工程技术' : '1D08',
                    '环境保护类' : '8A00',
                    '核与辐射检测防护技术' : '8A01',
                    '环境工程技术' : '8A02',
                    '环境管理与评价' : '8A03',
                    '环境监测技术' : '8A04',
                    '绿色低碳技术' : '8A05',
                    '生态保护技术' : '8A06',
                    '生态环境大数据技术' : '8A07',
                    '生态环境工程技术' : '8A08',
                    '生态环境修复技术' : '8A09',
                    '水净化与安全技术' : '8A10',
                    '智能环保装备技术' : '8A11',
                    '金属与非金属矿类' : '8B00',
                    '矿山智能开采技术' : '8B01',
                    '煤炭类' : '8C00',
                    '矿井建设工程技术' : '8C01',
                    '矿山机电与智能装备' : '8C02',
                    '煤层气采输技术' : '8C03',
                    '煤矿智能开采技术' : '8C04',
                    '煤炭清洁利用工程' : '8C05',
                    '煤炭清洁利用技术' : '8C06',
                    '通风技术与安全管理' : '8C07',
                    '气象类' : '8D00',
                    '大气探测技术' : '8D01',
                    '雷电防护技术' : '8D02',
                    '应用气象技术' : '8D03',
                    '智慧气象技术' : '8D04',
                    '石油与天然气类' : '8E00',
                    '石油工程技术' : '8E01',
                    '油气储运技术' : '8E02',
                    '油气地质勘探技术' : '8E03',
                    '油气智能开采技术' : '8E04',
                    '油田化学应用技术' : '8E05',
                    '资源勘查类' : '8F00',
                    '地质调查与矿产普查' : '8F01',
                    '国土资源调查与管理' : '8F02',
                    '矿产地质勘查' : '8F03',
                    '煤田地质勘查' : '8F04',
                    '生态地质调查' : '8F05',
                    '岩矿分析与鉴定' : '8F06',
                    '资源勘查工程技术' : '8F07',
            },
            'posiotion': {
                '销售/客服' : '01',
                '销售人员' : '3000',
                '销售助理' : '3012',
                '销售代表' : '3001',
                '销售工程师' : '3004',
                '大客户销售' : '3009',
                '电话销售' : '3005',
                '区域销售代表' : '3014',
                '渠道/分销专员' : '3002',
                '网络销售/在线销售' : '3010',
                '门店销售' : '3016',
                '促销员/导购员' : '5105',
                '客户代表' : '3003',
                '海外销售' : '3015',
                '直播销售' : '3013',
                '促销主管/督导/巡店' : '5117',
                '美容顾问' : '5001',
                '珠宝销售顾问' : '5116',
                '健身顾问/教练' : '6401',
                '地推专员' : '3017',
                '奢侈品业务' : '5115',
                '专柜彩妆顾问(ba)' : '5014',
                '医美咨询' : '1329',
                '团购业务员' : '3008',
                '经销商' : '3006',
                '酒店/宾馆销售' : '4902',
                '医学顾问' : '1340',
                '导游/旅行顾问' : '4909',
                '旅游产品销售' : '4919',
                '会籍顾问' : '3011',
                '导购管理' : '5123',
                '旅游策划师' : '4923',
                '销售高级管理' : '0200',
                '销售主管' : '0203',
                '销售经理' : '0202',
                '销售总监' : '0201',
                '区域销售主管' : '0236',
                '区域销售经理' : '0226',
                '区域销售总监' : '0230',
                '渠道/分销主管' : '0220',
                '渠道/分销经理' : '0207',
                '渠道/分销总监' : '0233',
                '业务拓展经理/主管' : '0232',
                '大客户管理' : '0235',
                '客户经理/主管' : '0208',
                '医药销售经理/主管' : '4111',
                '医疗器械销售经理/主管' : '4125',
                '城市经理' : '0237',
                '房地产销售经理/主管' : '6009',
                '团购经理/主管' : '0234',
                '客服' : '3200',
                '客服总监' : '3201',
                '客服经理' : '3202',
                '客服主管' : '3203',
                '客户关系经理/主管' : '3210',
                '客服专员/助理' : '3204',
                '网络/在线客服' : '3213',
                '咨询热线/呼叫中心客服' : '3208',
                '网店客服' : '6104',
                'vip专员' : '3212',
                '房地产客服' : '6006',
                '投诉专员' : '3211',
                '销售行政及商务' : '3100',
                '商务经理' : '3103',
                '商务助理' : '3105',
                '商务主管' : '3110',
                '商务专员' : '3111',
                '销售行政经理/主管' : '3101',
                '销售行政助理' : '3106',
                '销售行政专员' : '3102',
                '业务分析经理/主管' : '3108',
                '业务分析专员/助理' : '3109',
                '招投标管理' : '4122',
                '房地产项目招投标' : '4608',
                '医疗销售' : '8900',
                '医疗器械销售代表' : '4114',
                '医疗器械市场推广' : '4113',
                '医药代表' : '4112',
                '医药招商' : '4120',
                '医药学术推广' : '4126',
                '药品市场推广经理' : '4109',
                '药品市场推广主管' : '4140',
                '药品市场推广专员' : '4139',
                '房地产销售' : '2A00',
                '房地产销售专员' : '6010',
                '房地产中介/置业顾问' : '6001',
                '房地产店长/经理' : '6004',
                '教培销售' : '2C00',
                '课程顾问' : '8101',
                '招生老师' : '8102',
                '留学顾问' : '8104',
                '汽车销售' : '1E00',
                '汽车销售/经纪人' : '5903',
                '汽车服务顾问' : '5921',
                '汽车金融销售' : '5916',
                '二手车经纪人' : '5919',
                '金融销售' : '2B00',
                '金融产品销售' : '3315',
                '理财顾问' : '3326',
                '机构业务销售' : '3317',
                '销售支持' : '1D00',
                '售前技术支持经理/主管' : '8403',
                '售后技术支持经理/主管' : '8404',
                '售前技术支持工程师' : '8401',
                '售后技术支持工程师' : '8402',
                '解决方案经理' : '1D01',
                '互联网技术' : '02',
                '后端开发' : '0100',
                '软件工程师' : '0107',
                '高级软件工程师' : '0106',
                'java开发工程师' : '0121',
                'c开发工程师' : '0156',
                'c++开发工程师' : '0157',
                'c#开发工程师' : '0153',
                '.net开发工程师' : '0126',
                'go开发工程师' : '0152',
                'python开发工程师' : '0124',
                'php开发工程师' : '0120',
                'ruby开发工程师' : '0151',
                'node.js开发工程师' : '0158',
                '全栈工程师' : '0154',
                '系统架构设计师' : '0143',
                '大数据开发工程师' : '0130',
                'erp技术开发' : '0117',
                '多媒体开发工程师' : '0133',
                'gis工程师' : '0155',
                '系统分析员' : '0123',
                '爬虫开发工程师' : '0131',
                '脚本开发工程师' : '0132',
                '区块链开发' : '0128',
                '运维/技术支持' : '7900',
                '技术支持/维护工程师' : '7909',
                '技术支持/维护经理' : '7908',
                '运维工程师' : '7901',
                '运维开发' : '7915',
                '自动化运维工程师' : '7920',
                '网络工程师(it工程师)' : '7913',
                'it经理/it主管' : '7912',
                'erp实施顾问' : '7905',
                '系统工程师' : '7902',
                '网络安全工程师' : '7906',
                '技术文员/助理' : '0149',
                '网络管理(helpdesk)' : '7914',
                '系统集成工程师' : '7904',
                '数据库工程师(dba)' : '7903',
                '技术文档工程师' : '0150',
                '配置管理工程师' : '7910',
                '网站维护工程师' : '7907',
                '电脑维修' : '7918',
                '网络维修' : '7916',
                '手机维修' : '7917',
                '技术管理' : '2600',
                '项目助理' : '2610',
                '项目执行/协调人员' : '2608',
                '项目主管' : '2607',
                '项目经理' : '2606',
                '项目总监' : '2605',
                '数据分析经理/主管' : '7502',
                '测试经理' : '2705',
                '测试总监' : '2726',
                '技术经理' : '2604',
                '技术总监' : '2603',
                '首席技术执行官cto' : '2611',
                '首席信息官cio' : '2612',
                '测试' : '2700',
                '测试工程师' : '2725',
                '测试主管' : '2723',
                '软件测试工程师' : '2707',
                '硬件测试工程师' : '2957',
                '功能测试' : '2718',
                '标准化工程师' : '2704',
                '测试开发' : '2722',
                '自动化测试' : '2720',
                '性能测试' : '2719',
                '系统测试' : '2706',
                '安全测试' : '2724',
                '游戏测试' : '7821',
                '通信测试工程师' : '2816',
                '人工智能' : '7300',
                '算法工程师' : '7309',
                '机器视觉工程师' : '7307',
                '机器学习工程师' : '7301',
                '深度学习工程师' : '7302',
                '智能驾驶工程师' : '7120',
                '自然语言处理(nlp)' : '7308',
                '语音识别工程师' : '7306',
                '前端开发' : '7200',
                'web前端开发' : '7201',
                'html5开发工程师' : '7202',
                '数据' : '7500',
                '数据分析师' : '7501',
                'etl开发工程师' : '7503',
                '数据采集工程师' : '7506',
                '数据治理工程师' : '7508',
                'bi工程师' : '7504',
                '数据标注师' : '7512',
                '数据建模工程师' : '7507',
                '数据仓库工程师' : '7505',
                '密码技术应用员' : '7511',
                '电子数据取证分析师' : '7510',
                '移动开发' : '7700',
                'android开发工程师' : '7701',
                'ios开发工程师' : '7702',
                '移动开发工程师' : '7703',
                '小程序开发工程师' : '7705',
                '游戏开发' : '7800',
                'unity3d开发工程师' : '7811',
                'ue4开发工程师' : '7823',
                'cocos2d-x开发工程师' : '7810',
                '游戏开发工程师' : '7809',
                '销售技术支持' : '8400',
                '人事/行政' : '03',
                '人力资源' : '0600',
                '人事总监' : '0601',
                '人事经理' : '0602',
                'hrbp' : '0611',
                '人事主管' : '0603',
                '人事专员' : '0604',
                '人事助理' : '0605',
                '招聘专员/助理' : '0626',
                '招聘经理/主管' : '0606',
                '培训经理/主管' : '0609',
                '培训专员/助理/培训师' : '0610',
                '企业文化/员工关系/工会管理' : '0629',
                '薪资福利经理/主管' : '0607',
                '薪资福利专员/助理' : '0608',
                '绩效考核经理/主管' : '0627',
                '绩效考核专员/助理' : '0628',
                '人力资源信息系统专员' : '0630',
                '劳务派遣专员' : '0635',
                '行政/后勤' : '2300',
                '行政总监' : '2301',
                '行政经理/主管/办公室主任' : '2302',
                '行政专员/助理' : '2303',
                '文员' : '2311',
                '前台接待/总机/接待生' : '2305',
                '后勤' : '2306',
                '经理助理/秘书' : '2304',
                '党工团干事' : '2310',
                '档案管理员' : '2312',
                '电脑操作员/打字员' : '2308',
                '图书管理员/资料管理员' : '2307',
                '财务/税务/法务' : '04',
                '财务' : '0400',
                '首席财务官cfo' : '0444',
                '高级财务总监/财务总监' : '0401',
                '财务经理' : '0402',
                '财务顾问' : '0445',
                '财务专员' : '0458',
                '财务分析经理/主管' : '0406',
                '财务分析员' : '0407',
                '统计员' : '0446',
                '出纳员' : '0414',
                '注册会计师' : '0460',
                '财务主管/总账主管' : '0403',
                '财务助理/财务文员' : '0422',
                '成本经理/成本主管' : '0408',
                '成本管理员' : '0409',
                '资金经理/主管' : '0449',
                '资金专员' : '0450',
                '会计' : '2D00',
                '会计经理/主管' : '0404',
                '会计师' : '0405',
                '总账会计' : '2D01',
                '结算会计' : '2D02',
                '建筑/工程会计' : '2D03',
                '固定资产会计' : '0448',
                '会计助理' : '0457',
                '法务' : '1100',
                '法务总监' : '1111',
                '法务经理' : '1106',
                '法务主管' : '1113',
                '法律顾问' : '1114',
                '知识产权/专利/商标' : '1108',
                '法务专员/助理' : '1107',
                '审计/税务' : '2E00',
                '审计经理/主管' : '0410',
                '审计专员/助理' : '0419',
                '税务经理/主管' : '0411',
                '税务专员/助理' : '0412',
                '合规' : '1F00',
                '合规经理' : '1109',
                '合规主管' : '1F01',
                '合规专员' : '1F02',
                '风险控制' : '2209',
                '信审核查' : '2229',
                '监察人员' : '4612',
                '高级财务管理' : '2F00',
                '电子商务' : '05',
                '业务运营' : '8000',
                '运营助理' : '8053',
                '运营专员' : '8047',
                '运营主管' : '8048',
                '运营经理' : '8049',
                '网站运营专员' : '8016',
                '网站运营经理/主管' : '8003',
                '网络推广专员' : '8034',
                '网络推广经理/主管' : '8033',
                '用户运营' : '8041',
                '数据运营' : '8044',
                '产品运营' : '8057',
                '游戏运营' : '7814',
                '活动运营' : '8042',
                '信息流优化师' : '8046',
                '网站编辑' : '8007',
                '网站策划' : '8006',
                '电子竞技运营' : '7815',
                '电商运营' : '9000',
                '国内电商运营' : '6102',
                '跨境电商运营' : '6112',
                '店铺推广' : '6105',
                '品类运营' : '8051',
                '内容运营' : '9100',
                '新媒体运营' : '8010',
                '微信运营' : '8055',
                '直播运营' : '8059',
                '社区/社群运营' : '8058',
                '内容审核' : '8052',
                '线下运营' : '9300',
                '线下拓展运营' : '9301',
                '线下推广' : '9303',
                '车辆运营' : '9302',
                '电商综合管理' : '6100',
                '电商专员' : '6109',
                '电商经理/电商主管' : '6110',
                '电商总监' : '6111',
                '网店店长' : '6101',
                '高级运营管理' : '9400',
                '运营总监' : '8050',
                '首席运营官coo' : '0707',
                '首席营销官cmo' : '9401',
                '市场/公关' : '06',
                '市场/营销' : '0300',
                '市场/营销/拓展总监' : '0301',
                '市场/营销/拓展经理' : '0302',
                '市场/营销/拓展主管' : '0303',
                '市场/营销/拓展专员' : '0304',
                '品牌经理' : '0306',
                '促销经理' : '0310',
                '品牌主管' : '0307',
                '品牌专员' : '0330',
                '市场企划经理/主管' : '0336',
                '市场企划专员' : '0337',
                '市场分析/调研人员' : '0324',
                '市场助理' : '0305',
                'seo/sem' : '0339',
                '选址拓展/新店开发' : '0338',
                '互联网营销师' : '0340',
                '市场通路经理/主管' : '0308',
                '市场通路专员' : '0335',
                '广告' : '4200',
                '广告创意总监' : '4205',
                '广告创意/设计主管' : '4216',
                '广告创意/设计专员' : '4217',
                '广告客户总监/副总监' : '4201',
                '广告客户经理' : '4202',
                '广告客户主管' : '4218',
                '广告客户专员' : '4219',
                '文案/策划' : '4207',
                '企业策划人员' : '4209',
                '广告投放专员' : '4214',
                '广告销售' : '4213',
                '广告制作执行' : '4212',
                '广告创意/设计经理' : '4204',
                '美术指导' : '4211',
                '企业/业务发展经理' : '4208',
                '广告投放经理/主管' : '4215',
                '公关/媒介' : '4300',
                '公关总监' : '4315',
                '公关经理' : '4301',
                '公关主管' : '4302',
                '公关专员' : '4303',
                '公关/媒介助理' : '4310',
                '政府事务管理' : '4121',
                '活动策划' : '4313',
                '活动执行' : '4314',
                '媒介经理' : '4307',
                '媒介主管' : '4308',
                '媒介专员' : '4309',
                '会务/会展经理' : '4304',
                '会务/会展主管' : '4305',
                '会务/会展专员' : '4306',
                '媒介销售' : '4312',
                '设计' : '07',
                '建筑/室内设计' : '9700',
                '室内设计师助理' : '6917',
                '室内设计' : '6901',
                '室内设计经理/主管' : '6918',
                '室内设计总监' : '6919',
                '规划与设计' : '6904',
                '建筑设计师' : '6905',
                '园艺/园林/景观设计' : '6914',
                '暖通设计' : '6911',
                '建筑结构设计' : '6908',
                '建筑制图/模型/渲染' : '6909',
                '给排水设计' : '6912',
                '建筑机电设计' : '6910',
                '钢结构设计' : '6906',
                'bim工程师' : '6916',
                '幕墙设计' : '6907',
                '城市规划设计' : '6913',
                '家居设计' : '0941',
                '软装设计' : '6902',
                '家装顾问' : '6920',
                '照明设计' : '0934',
                '精装设计' : '6903',
                '陈列设计' : '0936',
                '工业设计' : '0900',
                '工业设计/产品设计' : '0919',
                '包装设计' : '0927',
                '仿真应用工程师' : '7410',
                '展览/展示/店面设计' : '0925',
                '家具设计' : '0940',
                '工艺品/珠宝设计鉴定' : '0920',
                '玩具设计' : '0929',
                '计算机辅助设计工程师(cad绘图)' : '7409',
                '互联网设计' : '7400',
                '美工/电商设计师' : '7419',
                'ui设计师' : '7412',
                '视觉设计师' : '7403',
                '网页设计师' : '7401',
                '多媒体设计' : '7416',
                '用户体验(ue/ux)设计师' : '7404',
                '交互设计师' : '7402',
                '用户研究' : '6617',
                'flash设计师' : '7406',
                '互联网设计经理/主管' : '7424',
                '互联网设计总监' : '7423',
                '平面设计' : '9600',
                '平面设计师' : '7413',
                '平面设计经理/主管' : '7421',
                '平面设计总监' : '7420',
                '服装设计' : '1A00',
                '服装/纺织设计' : '3801',
                '服装/纺织/皮革工艺师' : '3813',
                '面料辅料开发' : '3802',
                '服装/纺织设计总监' : '3812',
                '动画设计' : '9500',
                '动画/3d设计' : '7422',
                '绘画' : '7417',
                '原画师' : '7418',
                '特效设计师' : '7407',
                '广告设计' : '1B00',
                '游戏设计' : '9800',
                '游戏场景设计师' : '7819',
                '游戏界面设计师' : '7806',
                '游戏特效设计师' : '7817',
                '游戏角色设计师' : '7820',
                '游戏动作设计师' : '7818',
                '游戏原画师' : '7807',
                '游戏动画师' : '7808',
                'ue4特效师' : '7822',
                '高级设计管理' : '1C00',
                '产品' : '08',
                '互联网产品经理' : '6600',
                '产品经理/主管' : '6602',
                '产品专员' : '6601',
                '产品助理' : '6603',
                '需求工程师' : '6609',
                '电商产品经理' : '6608',
                '用户产品经理' : '6607',
                '数据产品经理' : '6611',
                '增长产品经理' : '6616',
                '策略产品经理' : '6613',
                '商业化产品经理' : '6614',
                'ai产品经理' : '6612',
                '平台产品经理' : '6615',
                '硬件产品经理' : '8600',
                '智能硬件产品经理' : '8604',
                '芯片产品经理' : '8601',
                'iot产品经理' : '8602',
                'ar/vr产品经理' : '8603',
                '游戏策划' : '8500',
                '游戏策划师' : '7801',
                '游戏数值策划' : '7803',
                '游戏系统策划' : '7802',
                '游戏文案策划/剧情策划' : '7805',
                '游戏关卡策划' : '7804',
                '游戏制作人' : '8501',
                '高级产品管理' : '8800',
                '高级产品总监/产品总监' : '6604',
                '首席产品官cpo' : '8801',
                '产品vp' : '8802',
                '其他产品经理' : '8700',
                '金融产品经理' : '3312',
                '旅游产品经理' : '8701',
                '医药产品经理' : '8702',
                '化妆品产品经理' : '8703',
                '电子产品经理/产品工程师' : '2954',
                '通信产品经理/产品工程师' : '2813',
                '生产制造' : '09',
                '工程/机械' : '0500',
                '机械工程师' : '0539',
                '产品工艺/制程工程师' : '0547',
                '技术研发工程师' : '0511',
                '工程/设备工程师' : '0515',
                '结构工程师' : '0561',
                '项目管理' : '0584',
                '维修工程师' : '0537',
                '数控操机' : '6201',
                '机械设计' : '0586',
                '机电工程师' : '0544',
                '工业工程师' : '0560',
                '工程/机械绘图员' : '0523',
                '模具工程师' : '0548',
                '技术研发经理/主管' : '0510',
                '材料工程师' : '0582',
                '电力工程师/技术员' : '0569',
                '装配工程师/技师' : '0581',
                '数控编程' : '6202',
                '工程/设备经理' : '0513',
                '注塑工程师/技师' : '0563',
                'cnc工程师' : '0566',
                '空调/热能工程师' : '0585',
                '工程/设备主管' : '0514',
                '实验室负责人/工程师' : '0512',
                '模具设计' : '0587',
                '焊接工程师/技师' : '0564',
                '水利/水电工程师' : '0577',
                '光伏系统工程师' : '0583',
                '夹具工程师/技师' : '0565',
                '产品规划工程师' : '0559',
                '铸造/锻造工程师/技师' : '0562',
                '飞行器设计与制造' : '0573',
                '维修经理/主管' : '0580',
                '船舶工程师' : '0572',
                '冲压工程师/技师' : '0567',
                '光源与照明工程' : '0570',
                '锅炉工程师/技师' : '0568',
                '轨道交通工程师/技术员' : '0575',
                '汽车/摩托车工程师' : '0571',
                '飞机维修机械师' : '0576',
                '技工/普工' : '3700',
                '普工/操作工' : '3710',
                '技工' : '3701',
                '电工' : '3706',
                '机修工' : '6203',
                '钳工' : '6210',
                '焊工' : '3703',
                '组装工' : '3715',
                '包装工' : '3716',
                '叉车司机' : '3732',
                '模具工' : '6217',
                '车工' : '6205',
                '磨工' : '6206',
                '学徒工' : '3727',
                '切割技工' : '6216',
                '氩弧焊工' : '3717',
                '电梯工' : '3725',
                '铣工' : '6207',
                '空调工' : '3708',
                '注塑工' : '6221',
                '仪表工' : '3720',
                '钣金工' : '6214',
                '折弯工' : '6204',
                '锅炉工' : '3726',
                '油漆工' : '2140',
                '冲压工' : '6208',
                '抛光工' : '6215',
                '电力线路工' : '3718',
                '木工' : '3723',
                '喷塑工' : '3722',
                '钻工' : '6211',
                '铆工' : '6213',
                '水工' : '3709',
                '吊车司机' : '3728',
                '镗工' : '6212',
                '电镀工' : '3721',
                '3d打印操作员' : '3730',
                '吹膜工' : '6220',
                '挖掘机司机' : '3729',
                '硫化工' : '6219',
                '炼胶工' : '6218',
                '刨工' : '6209',
                '旋压工' : '3719',
                '模切' : '3731',
                '铲车司机' : '3733',
                '质量安全' : '3600',
                '质检员/测试员(qc)' : '3604',
                '质量管理/测试工程师(qa/qc工程师)' : '3603',
                '质量管理/测试主管(qa/qc主管)' : '3602',
                '质量管理/测试经理(qa/qc经理)' : '3601',
                '环境/健康/安全工程师(ehs)' : '3610',
                '环境/健康/安全经理/主管(ehs)' : '3609',
                '体系工程师' : '3608',
                '安全员' : '3614',
                '供应商管理' : '3611',
                '供应商质量工程师' : '3616',
                '审核员' : '3615',
                '认证工程师' : '3607',
                '采购材料、设备质量管理' : '3612',
                '可靠度工程师' : '3605',
                '故障分析工程师' : '3606',
                '生产/营运' : '3500',
                '生产计划/物料管理(pmc)' : '3508',
                '生产领班/组长' : '3515',
                '生产主管' : '3509',
                '生产经理/车间主任' : '3507',
                '生产文员' : '3512',
                '项目工程师' : '3504',
                '项目经理/主管' : '3503',
                '工厂经理/厂长' : '3501',
                '设备主管' : '3516',
                '营运主管' : '3506',
                '营运经理' : '3505',
                '生产总监' : '3514',
                '化验员' : '3510',
                '生产跟单' : '3518',
                '厂务' : '3517',
                '总工程师/副总工程师' : '3502',
                '汽车研发设计' : '7100',
                '汽车设计工程师' : '7102',
                '汽车电子工程师' : '7106',
                '新能源电池工程师' : '7114',
                '电气/电器工程师' : '7107',
                '汽车项目管理' : '7101',
                '内外饰工程师' : '7105',
                '汽车结构工程师' : '7104',
                '底盘工程师' : '7111',
                '汽车试验工程师' : '7113',
                '新能源电机工程师' : '7116',
                '新能源电控工程师' : '7115',
                '车身/造型设计' : '7103',
                '汽车安全性能工程师' : '7112',
                '研发总监/部长/专家' : '7121',
                '动力总成工程师' : '7109',
                '汽车标定工程师' : '7117',
                '发动机工程师' : '7110',
                '附件系统工程师' : '7108',
                '车联网工程师' : '7119',
                '智能驾驶测试工程师' : '7124',
                '发动机匹配工程师' : '7118',
                '服装/纺织/皮革' : '3800',
                '浆纱工' : '3828',
                '服装/纺织/皮革跟单' : '3804',
                '服装纺织质检员(qa/qc)' : '3805',
                '打样/制版' : '3807',
                '缝纫工' : '3816',
                '面料辅料采购' : '3803',
                '纸样师/车板工' : '3808',
                '样衣工' : '3819',
                '服装领班' : '3814',
                '裁剪工' : '3815',
                '裁床' : '3809',
                '烫工' : '3818',
                '板房/楦头/底格出格师' : '3806',
                '纺织工' : '3820',
                '印染工' : '3823',
                '电脑放码员' : '3811',
                '手缝工' : '3817',
                '挡车工' : '3825',
                '配色工' : '3822',
                '针织工' : '3821',
                '漂染工' : '3824',
                '整经工' : '3826',
                '细纱工' : '3827',
                '汽车制造' : '5400',
                '汽车质量工程师' : '5404',
                '客户质量工程师' : '5424',
                '汽车装配工艺工程师' : '5406',
                '焊接工艺工程师' : '5426',
                '过程质量工程师' : '5423',
                '涂装工艺工程师' : '5428',
                '前期质量工程师' : '5422',
                '冲压工艺工程师' : '5427',
                '总装工程师' : '5425',
                '印刷包装' : '6300',
                '印刷机械机长' : '6309',
                '印刷工' : '6301',
                '印刷排版/制版' : '6307',
                '切纸机操作工' : '6314',
                '校对/录入' : '6302',
                '调色员' : '6304',
                '复卷工' : '6317',
                '调墨技师' : '6311',
                '烫金工' : '6305',
                '装订工' : '6308',
                '数码直印/菲林输出' : '6310',
                '压痕工' : '6316',
                '晒版员' : '6306',
                '裱胶工' : '6315',
                '电分操作员' : '6312',
                '打稿机操作员' : '6313',
                '通信/电子' : '10',
                '电子/电器/仪器仪表' : '2900',
                '电气工程师/技术员' : '2904',
                '嵌入式软件开发(linux/单片机/plc/dsp等)' : '2910',
                '硬件工程师' : '2955',
                '电子工程师/技术员' : '2903',
                '自动控制工程师/技术员' : '2908',
                '电子技术研发工程师' : '2917',
                '电池/电源开发' : '2911',
                '电子/电器维修工程师/技师' : '2920',
                '电子软件开发(arm/mcu等)' : '2909',
                '高级硬件工程师' : '2956',
                '激光/光电子技术' : '2918',
                '嵌入式硬件开发(主板机等)' : '2919',
                'plc工程师' : '2966',
                '仪器/仪表/计量分析师' : '2914',
                '电子工艺工程师' : '2951',
                'pcb工程师' : '2964',
                'smt工程师' : '2965',
                '机器人调试工程师' : '2963',
                '电子元器件工程师' : '2962',
                '电子销售工程师' : '2952',
                '计量工程师' : '2958',
                '电路工程师/技术员(模拟/数字)' : '2905',
                '电子设备工程师' : '2959',
                '变压器与磁电工程师' : '2921',
                '电声/音响工程师/技术员' : '2906',
                '家用电器/数码产品研发' : '2913',
                '电子文档工程师' : '2953',
                '安防系统工程师' : '2925',
                '智能硬件装调员' : '2970',
                '工业视觉系统运维员' : '2971',
                '服务机器人应用技术员' : '2969',
                '半导体/芯片' : '6700',
                '集成电路ic设计/应用工程师' : '6701',
                'fae 现场应用工程师' : '6712',
                '半导体技术' : '6707',
                '半导体工艺工程师' : '6723',
                '半导体设备工程师' : '6739',
                '半导体测试工程师' : '6750',
                '半导体器件工程师' : '6761',
                'fpga开发工程师' : '6728',
                '芯片销售工程师' : '6746',
                'ic验证工程师' : '6702',
                '模拟芯片工程师' : '6731',
                '版图设计工程师' : '6722',
                '半导体产品经理/产品工程师' : '6748',
                '工艺整合工程师(pie)' : '6740',
                '芯片测试工程师' : '6738',
                '封装工程师' : '6760',
                '数字前端工程师' : '6733',
                '失效分析工程师(fa)' : '6741',
                '封装研发工程师' : '6744',
                '数字后端工程师' : '6737',
                '模拟版图工程师' : '6732',
                '射频芯片设计' : '6730',
                '芯片架构工程师' : '6727',
                '可测性设计工程师(dft)' : '6736',
                'mems工程师' : '6729',
                'eda工程师' : '6735',
                'fpga原型验证工程师' : '6734',
                '硬件开发' : '3A00',
                '通信技术开发与应用' : '2800',
                '通信技术工程师' : '2801',
                '通信网络工程师' : '2807',
                '通信项目管理' : '2821',
                '通信电源工程师' : '2808',
                '通信设备工程师' : '2820',
                '通信销售工程师' : '2817',
                '无线通信工程师' : '2803',
                '光通信工程师' : '2814',
                '数据通信工程师' : '2805',
                '射频工程师' : '2815',
                '有线传输工程师' : '2802',
                '基站工程师' : '2818',
                '核心网工程师' : '2819',
                '技术项目管理' : '3B00',
                '建筑/房地产' : '11',
                '建筑工程' : '2100',
                '工程造价师/预结算经理' : '2105',
                '建筑工程管理/项目经理' : '2106',
                '预结算员' : '2124',
                '结构/土木/土建工程师' : '2102',
                '资料员' : '2130',
                '给排水/暖通工程' : '2104',
                '建筑安装施工员' : '2111',
                '建筑工程师' : '2101',
                '工程监理' : '2107',
                '智能大厦/综合布线/安防/弱电' : '2126',
                '建筑机电工程师' : '2103',
                '消防安全' : '2112',
                '测绘/测量' : '2120',
                '公路/桥梁/港口/隧道工程' : '2118',
                '高级建筑工程师/总工' : '2123',
                '市政工程师' : '2132',
                '精装修工程师' : '2146',
                '建筑项目助理' : '2133',
                '材料员' : '2149',
                '劳务员' : '2150',
                '标准员' : '2151',
                '机械员' : '2152',
                '管道/暖通' : '2144',
                '合同管理' : '2128',
                '岩土工程' : '2119',
                '幕墙工程师' : '2122',
                '开发报建' : '2127',
                '建筑工程验收' : '2121',
                '工长' : '2145',
                '楼宇自动化' : '2125',
                '房修工程师' : '2147',
                '物业管理' : '4700',
                '保安人员' : '4711',
                '保安经理' : '4710',
                '招商/租赁/租售' : '4704',
                '物业管理专员/助理' : '4703',
                '物业管理主管' : '4714',
                '物业管理经理' : '4702',
                '物业维修员' : '4706',
                '写字楼运营' : '4719',
                '保洁' : '4712',
                '物业设施管理人员' : '4705',
                '物业机电维修工' : '4715',
                '绿化工' : '4713',
                '物业机电工程师' : '4708',
                '长租公寓管家/养老专员' : '4717',
                '停车管理员' : '4709',
                '高级物业顾问/物业顾问' : '4701',
                '前介工程师' : '4716',
                '房地产销售与中介' : '6000',
                '房地产评估' : '6002',
                '房地产内勤' : '6007',
                '建筑规划与设计' : '6900',
                '家装设计' : '6921',
                '房地产开发' : '4600',
                '房地产项目/策划专员' : '4613',
                '房地产项目/策划主管' : '4614',
                '房地产项目/策划经理' : '4601',
                '房产项目配套工程师' : '4603',
                '房地产投资管理' : '4604',
                '房地产资产管理' : '4611',
                '房地产投资分析' : '4610',
                '建筑/装修工人' : '4D00',
                '混凝土工' : '2136',
                '瓦工' : '2135',
                '施工开料工' : '2143',
                '钢筋工' : '2138',
                '砌筑工' : '2134',
                '浇注工' : '2137',
                '抹灰工' : '2142',
                '医药/医疗' : '12',
                '生物制药' : '4100',
                '生物工程/生物制药' : '4101',
                '药品生产/质量管理' : '4108',
                '医药技术研发人员' : '4104',
                '化学分析测试员' : '4116',
                '医药技术研发管理人员' : '4103',
                '临床研究员' : '4105',
                '药物合成/有机合成研究员' : '4134',
                '药品注册' : '4107',
                '临床协调员' : '4106',
                '药物分析研究员' : '4131',
                '试剂研发工程师' : '4129',
                '制剂研究员' : '4130',
                '细胞培养技术员' : '4135',
                '动物实验技术员' : '4138',
                '药理研究员' : '4132',
                '试剂研发经理' : '4128',
                '药物警戒专员' : '4137',
                '病理研究员' : '4133',
                '药物警戒经理' : '4136',
                '医疗器械' : '5A00',
                '医疗器械生产/质量管理' : '4118',
                '医疗器械维修人员' : '4119',
                '医疗器械研发' : '4124',
                '医疗器械注册' : '4117',
                '医生/医技' : '1300',
                '医学检验' : '1310',
                '医院管理人员' : '1302',
                '药库主任/药剂师' : '1304',
                '内科医生' : '1301',
                '超声影像/放射科医师' : '1327',
                '综合门诊/全科医生' : '1328',
                '专科医生' : '1318',
                '牙科医生' : '1319',
                '理疗师' : '1321',
                '验光师' : '1326',
                '健康管理师' : '1330',
                '外科医生' : '1317',
                '中医科医生' : '1322',
                '营养师' : '1314',
                '针灸/推拿' : '1313',
                '导医' : '1336',
                '眼科医生' : '1339',
                '心理咨询师' : '1335',
                '美容整形师' : '1320',
                '儿科医生' : '1325',
                '公共卫生/疾病控制' : '1323',
                '核酸检测员' : '1331',
                '妇产科医生' : '1337',
                '麻醉医生' : '1308',
                '心理医生' : '1309',
                '消毒员' : '1333',
                '防疫员' : '1332',
                '护理/护士' : '5B00',
                '护士/护理人员' : '1305',
                '护理主任/护士长' : '1324',
                '临床试验' : '4F00',
                '临床数据分析员' : '4123',
                '临床监查员' : '4127',
                '生活服务/零售' : '13',
                '零售' : '5100',
                '店员/营业员' : '5102',
                '门店经理/店长' : '5101',
                '品牌/连锁招商管理' : '5114',
                '收银员' : '5119',
                '商品管理' : '5130',
                '品类管理' : '5112',
                '理货员' : '5121',
                '兼职店员' : '5106',
                '店长助理' : '5122',
                '陈列员' : '5104',
                '生鲜食品加工/处理' : '5110',
                '陈列管理' : '5124',
                '安防主管' : '5113',
                '防损员/内保' : '5108',
                '收货员' : '5120',
                '收银主管' : '5103',
                '熟食加工' : '5111',
                '交通运输服务' : '1800',
                '货运司机' : '1831',
                '商务司机' : '1810',
                '乘务员' : '1801',
                '出租车司机' : '1832',
                '地勤人员' : '1824',
                '客运司机' : '1830',
                '代驾' : '1840',
                '特种车司机' : '1835',
                '班车司机' : '1833',
                '船员' : '1828',
                '站务人员' : '1842',
                '船长/副船长' : '1827',
                '列车/地铁司机' : '1826',
                '驾校教练' : '1839',
                '空乘人员' : '1823',
                '飞机机长/副机长' : '1822',
                '列车/地铁车长' : '1825',
                '美容美发' : '5000',
                '美容师' : '5019',
                '美容培训师/导师' : '5016',
                '美容店长' : '5018',
                '化妆师' : '5020',
                '美甲师' : '5006',
                '美容助理' : '5002',
                '美体师' : '5017',
                '发型助理/学徒' : '5005',
                '发型师' : '5004',
                '彩妆培训师' : '5013',
                '造型师' : '5021',
                '瘦身顾问' : '5003',
                '美发店长' : '5022',
                '服务员' : '6B00',
                '餐饮服务员' : '4803',
                '客房服务员/楼面服务员' : '4906',
                '娱乐服务员' : '6510',
                '前台迎宾' : '6511',
                '娱乐领班' : '6509',
                '家政服务' : '5200',
                '清洁工' : '5205',
                '家政服务/保姆' : '5206',
                '育婴师/保育员' : '5210',
                '月嫂' : '5209',
                '护工' : '5211',
                '钟点工' : '5212',
                '家电维修' : '5216',
                '寻呼员/话务员' : '5203',
                '洗衣工' : '5213',
                '送水工' : '5214',
                '保镖' : '5202',
                '运动健身' : '6400',
                '体育运动教练' : '6407',
                '舞蹈老师' : '6403',
                '游泳教练' : '6404',
                '救生员' : '6405',
                '瑜伽老师' : '6402',
                '高尔夫教练' : '6406',
                '保健理疗' : '5E00',
                '按摩' : '5007',
                'spa 技师' : '5023',
                '足疗' : '5024',
                '婚庆' : '6A00',
                '婚礼/庆典策划服务' : '6502',
                '司仪' : '6501',
                '宠物服务' : '5F00',
                '宠物护理/美容' : '5010',
                '宠物医生' : '5F01',
                '宠物医生助理' : '5F02',
                '宠物美容师助理' : '5F03',
                '训犬师' : '5F04',
                '物流/供应链' : '14',
                '物流/运输' : '0800',
                '物流专员/助理' : '0814',
                '物流经理' : '0801',
                '物流主管' : '0802',
                '单证员' : '0812',
                '物流销售' : '0837',
                '报关与报检' : '0811',
                '运输经理/主管' : '0810',
                '物流总监' : '0827',
                '海关事务管理' : '0832',
                '仓储' : '4B00',
                '仓库管理员' : '0809',
                '仓库经理/主管' : '0808',
                '仓储理货员' : '0823',
                '仓库文员' : '0840',
                '配送管理' : '3F00',
                '货运代理' : '0829',
                '快递员' : '0813',
                '船务/空运陆运操作' : '0815',
                '订单处理员' : '0834',
                '调度员' : '0831',
                '安检员' : '0835',
                '集装箱业务' : '0830',
                '供应链' : '4C00',
                '物料专员' : '0841',
                '物料主管' : '0842',
                '供应链专员' : '0844',
                '供应链主管' : '0843',
                '供应链经理' : '0825',
                '供应链总监' : '0828',
                '物料经理' : '0803',
                '装卸搬运' : '4A00',
                '分拣员' : '0838',
                '搬运工' : '0836',
                '装卸工' : '0839',
                '采购/贸易' : '15',
                '采购' : '3900',
                '采购员' : '3904',
                '采购助理' : '3905',
                '采购主管' : '3903',
                '采购经理' : '3902',
                '供应商开发' : '3909',
                '采购总监' : '3901',
                '买手' : '3908',
                '贸易' : '4000',
                '贸易/外贸专员/助理' : '4002',
                '业务跟单' : '4006',
                '贸易/外贸经理/主管' : '4001',
                '外贸销售' : '4009',
                '助理业务跟单' : '4007',
                '国内贸易人员' : '4003',
                '高级业务跟单' : '4005',
                '业务跟单经理' : '4004',
                '金融' : '3300',
                '金融/经济研究员' : '3304',
                '金融衍生品' : '3336',
                '催收' : '3340',
                '互联网金融' : '3335',
                '公司金融顾问' : '3321',
                '拍卖/担保/典当业务' : '3310',
                '信托' : '3334',
                '保险' : '3400',
                '保险业务经理/主管' : '3403',
                '保险业务推动/督导' : '3415',
                '保险产品开发/项目策划' : '3402',
                '保险经纪人/保险代理' : '3404',
                '保险客户服务/续期管理' : '3409',
                '保险内勤' : '3411',
                '保险理赔' : '3408',
                '保险电销' : '3414',
                '保险核保' : '3407',
                '保险培训师' : '3410',
                '保险精算师' : '3401',
                '储备经理人' : '3406',
                '契约管理' : '3413',
                '银行' : '2200',
                '行长/副行长' : '2207',
                '银行客户总监' : '2231',
                '高级客户经理/客户经理' : '2213',
                '公司业务客户经理' : '2226',
                '公司业务部门经理/主管' : '2225',
                '综合业务经理/主管' : '2227',
                '个人业务客户经理' : '2224',
                '个人业务部门经理/主管' : '2223',
                '信贷管理' : '2215',
                '信用卡销售' : '2222',
                '理财经理' : '2233',
                '银行柜员' : '2216',
                '综合业务专员' : '2228',
                '营业部大堂经理' : '2230',
                '资产评估/分析' : '2208',
                '资产管理' : '8308',
                '小微信贷专员' : '2234',
                '客户主管' : '2235',
                '客户专员' : '2236',
                '清算人员' : '2211',
                '进出口/信用证结算' : '2210',
                '外汇交易' : '2212',
                '证券' : '3C00',
                '营业部总经理/副总经理' : '3318',
                '证券/期货/外汇经纪人' : '3301',
                '股票/期货操盘手' : '3303',
                '证券投资顾问' : '3327',
                '证券分析师' : '3302',
                '证券交易员' : '3320',
                '基金经理' : '3341',
                '量化研究' : '3316',
                '投融资' : '8300',
                '融资总监' : '8310',
                '融资经理/融资主管' : '8312',
                '融资顾问' : '8311',
                '融资专员' : '8313',
                '投资总监' : '8301',
                '投资经理' : '8302',
                '投资顾问' : '8303',
                '投资银行业务' : '8304',
                '投资者关系' : '8305',
                '投后管理' : '8306',
                '投资并购' : '8307',
                '期货' : '3D00',
                '期货分析师' : '3319',
                '汽车' : '17',
                '汽车销售与服务' : '5900',
                '售后服务/客户服务' : '5902',
                '汽车维修' : '5907',
                '汽车钣金' : '5913',
                '4s店经理/维修站经理' : '5901',
                '汽车喷漆' : '5914',
                '二手车评估师' : '5904',
                '汽车改装' : '5906',
                '车险定损/理赔' : '5915',
                '汽车电工' : '5912',
                '汽车检验/检测' : '5905',
                '洗车工' : '5908',
                '加油站工作员' : '5910',
                '汽车金融专员' : '5917',
                '汽车金融经理' : '5918',
                '汽车救援员' : '5920',
                '新能源汽车' : '3E00',
                '科研/教育/培训' : '18',
                '教师' : '1200',
                '英语老师' : '1219',
                '讲师/助教' : '1204',
                '幼教' : '1207',
                '高中教师' : '1232',
                '职业技术教师' : '1211',
                '数学老师' : '1220',
                '小学教师' : '1209',
                '语文老师' : '1221',
                '日语老师' : '1224',
                '物理老师' : '1222',
                '初中教师' : '1231',
                '美术老师' : '1228',
                '兼职老师' : '1210',
                '化学老师' : '1223',
                '音乐老师' : '1226',
                '体育老师' : '1216',
                '其他外语老师' : '1215',
                '家教' : '1205',
                '大学教授' : '1208',
                '早教老师' : '1225',
                '留学考试老师(sat/toefl/ielts等)' : '1234',
                '编程老师' : '1235',
                '钢琴老师' : '1233',
                '在线辅导老师' : '1218',
                '配班老师' : '1341',
                '科研' : '1000',
                '科研人员' : '1001',
                '科研管理人员' : '1002',
                '教育咨询' : '8100',
                '学习规划师' : '8103',
                '教育管理' : '8200',
                '院校教务管理人员' : '8203',
                '班主任/辅导员' : '8202',
                '校长' : '8201',
                '教研员' : '8206',
                '教研组长/主管' : '8205',
                '园长' : '8204',
                '教师培训/师训' : '8207',
                '特长教育/培训' : '5700',
                '培训讲师' : '5702',
                '培训督导' : '5701',
                '培训助理' : '5704',
                '拓展培训' : '5708',
                '培训管理' : '5D00',
                '培训产品开发' : '5707',
                '培训策划' : '5703',
                '餐饮' : '19',
                '前厅' : '4800',
                '送餐员' : '4815',
                '咖啡师' : '4816',
                '餐厅领班' : '4802',
                '礼仪/迎宾' : '4804',
                '餐饮大堂经理' : '4819',
                '杂工' : '4817',
                '餐饮收银员' : '4818',
                '茶艺师' : '4809',
                '调酒师/侍酒师/吧台员' : '4808',
                '传菜员' : '4825',
                '调饮师' : '4826',
                '传菜主管' : '4811',
                '餐饮预订员' : '4824',
                '后厨' : '6C00',
                '中餐厨师' : '4807',
                '行政主厨/厨师长' : '4806',
                '配菜/打荷' : '4813',
                '面点师' : '4822',
                '厨师助理/学徒' : '4812',
                '西餐厨师' : '4820',
                '西点师' : '4823',
                '洗碗工' : '4814',
                '日式厨师' : '4821',
                '餐饮管理' : '6D00',
                '餐饮店长/经理' : '4801',
                '食品安全管理师' : '4827',
                '能源/环保/化工' : '20',
                '化工' : '5500',
                '化工技术应用/化工工程师' : '5501',
                '化工实验室研究员/技术员' : '5502',
                '食品/饮料研发' : '5507',
                '化妆品研发' : '5506',
                '有机合成研究员' : '5511',
                '涂料研发工程师' : '5503',
                '塑料工程师' : '5505',
                '配色技术员' : '5504',
                '造纸研发' : '5509',
                '酒体设计师' : '5510',
                '环保' : '5600',
                '环保工程师' : '5601',
                '水处理工程师' : '5602',
                '环保检测' : '5605',
                '环境影响评价工程师' : '5604',
                '废气处理工程师' : '5608',
                '生态治理/规划' : '5609',
                '水质检测员' : '5606',
                '固废工程师' : '5607',
                '碳排放管理员' : '5610',
                '能源' : '4E00',
                '石油天然气技术人员' : '0578',
                '矿产勘探/地质勘测工程师' : '0579',
                '文化/传媒' : '21',
                '演员/主播' : '6500',
                '主播/主持人' : '4405',
                '网络主播' : '6512',
                '带货主播' : '6514',
                '经纪人/星探' : '4404',
                '主播助理' : '6513',
                '驻唱/歌手' : '6504',
                '模特' : '6506',
                '舞蹈演员' : '6505',
                '演员/群众演员' : '6507',
                '网店模特' : '6107',
                'dj' : '6503',
                '影视/媒体' : '4400',
                '摄影师/摄像师' : '4406',
                '视频剪辑' : '4416',
                '后期制作' : '4411',
                '导演/编导' : '4402',
                '影视策划/制作人员' : '4401',
                '配音员' : '4408',
                '编剧' : '4417',
                '艺术/设计总监' : '4403',
                '灯光师' : '4415',
                '艺术指导/舞台美术设计' : '4414',
                '制片人' : '4418',
                '音效师' : '4407',
                '放映员' : '4413',
                '放映经理/主管' : '4412',
                '直播场控' : '4419',
                '直播中控' : '4420',
                '直播助理' : '4421',
                '编辑/出版' : '4500',
                '编辑' : '4502',
                '排版设计' : '4505',
                '作家/撰稿人' : '4517',
                '记者' : '4503',
                '出版/发行' : '4507',
                '美术编辑' : '4504',
                '总编/副总编' : '4501',
                '电话采编' : '4516',
                '高级管理' : '0700',
                '总裁助理/总经理助理' : '0703',
                '总监/部门经理' : '0705',
                '副总经理/副总裁' : '0702',
                '首席执行官ceo/总裁' : '0701',
                '企业秘书/董事会秘书' : '0711',
                '办事处/分公司/分支机构经理' : '0709',
                '办事处首席代表' : '0708',
                '咨询/法律/翻译' : '23',
                '咨询/顾问' : '1400',
                '专业顾问' : '1401',
                '猎头/人才中介' : '1408',
                '咨询员' : '1404',
                '咨询经理' : '1403',
                '行业研究员' : '1411',
                '管理咨询师' : '1410',
                '咨询总监' : '1402',
                '专业培训师' : '1406',
                '调研员' : '1409',
                '情报信息分析人员' : '1407',
                '翻译' : '2000',
                '英语翻译' : '2001',
                '日语翻译' : '2002',
                '韩语/朝鲜语翻译' : '2007',
                '俄语翻译' : '2005',
                '德语翻译' : '2003',
                '西班牙语翻译' : '2006',
                '法语翻译' : '2004',
                '泰语翻译' : '2012',
                '葡萄牙语翻译' : '2011',
                '阿拉伯语翻译' : '2009',
                '中国方言翻译' : '2013',
                '意大利语翻译' : '2010',
                '其他语种翻译' : '2008',
                '录入校对员' : '2014',
                '律师' : '5C00',
                '事务所律师' : '5C02',
                '诉讼律师' : '5C03',
                '民事律师' : '5C04',
                '专利律师' : '5C05',
                '知识产权律师' : '5C06',
                '律师助理' : '1103',
                '律师合伙人' : '5C01',
                '书记员' : '5C07',
                '检察官助理' : '5C08',
                '酒店/旅游' : '24',
                '酒店' : '4900',
                '酒店/宾馆经理' : '4901',
                '酒店前台' : '4905',
                '清洁服务人员' : '4908',
                '管家部经理/主管' : '4914',
                '酒店大堂经理' : '4903',
                '宾客服务经理' : '4915',
                '楼面经理' : '4904',
                '宴会管理' : '4912',
                '行李员' : '4907',
                '健身房服务' : '4918',
                '预订员' : '4917',
                '预订主管' : '4916',
                '旅游' : '9200',
                '票务' : '4910',
                '行程管理/计调' : '4920',
                '研学项目经理/主管' : '4922',
                '签证专员' : '4921',
                '机场代表' : '4913',
                '政府机构/农业' : '25',
                '农林牧渔' : '5800',
                '农业技术员' : '5808',
                '饲养员' : '5805',
                '畜牧师' : '5804',
                '农艺师' : '5803',
                '场长(农/林/牧/渔业)' : '5802',
                '动物营养/饲料研发' : '5806',
                '养殖部主管' : '5801',
                '驯兽师/助理驯兽师' : '5810',
                '兽医' : '1315',
                '政府/非盈利机构' : '1500',
                '志愿者/社会工作者' : '1502',
                '公务员' : '1501',
                '城市管理网格员' : '1503'},

        }
        work_location = work_location if work_location else "深圳"
        expectJobArea = (job51_args.get("expectJobArea").get(work_location) if work_location else '040000') if (job51_args.get("expectJobArea").get(work_location) if work_location else '040000') else ''
        degree_ = (job51_args.get("degree").get(degree) if degree else '') if (job51_args.get("degree").get(degree) if degree else '') else ''
        # major_ = (job51_args.get("major").get(major) if major else '') if (job51_args.get("major").get(major) if major else '') else ''
        gender_ = (job51_args.get("sex").get(gender) if gender else '') if (job51_args.get("sex").get(gender) if gender else '') else ''
        search_tags = " ".join(search_tags) if search_tags else search_tags
        expectFunc_ = (job51_args.get("posiotion").get(position_name) if position_name else '') if (job51_args.get("posiotion").get(position_name) if position_name else '') else ''

        task_dict = {
            "keyword":search_tags,
            "workYearFrom":min_work_year if min_work_year else '',
            "workYearTo":max_work_year if max_work_year else '',
            "expectJobArea":expectJobArea,
            "degreeFrom":degree_,
            "degreeTo":degree_,
            "ageFrom":"",
            "ageTo":"",
            "expectFunc":expectFunc_,
            "major": "", #  major_,
            "changeWorkCountFrom":"",
            "changeWorkCountTo":"",
            "graduateFrom":"",
            "graduateTo": "",
            "chkUnreadResume": '1',
            "sex": gender_,
            "resumeActiveDate":'1' # 近一周
        }
        self.job51_task_dict[position_name] = [task_dict]

    def run(self):
        collection = self.db.position
        sort = [("upd_time", -1)]
        position_list = collection.find({}).sort(sort)

        for position in position_list:
            major = position.get("major", "")
            gender = position.get("gender", "")
            degree = position.get("degree", "")
            work_year = position.get("work_year", "")
            search_tags = position.get("search_tags", [])
            position_name = position.get("position_name", "")
            work_location = position.get("work_location", "")
            # print(position_name)
            # print(f"position: {position}\n")

            if not position_name:
                continue
            search_tags_new = []
            for search_tag in search_tags:
                search_tag = search_tag.replace("固件开发", "固件").replace("逆变器硬件方案", "逆变器").replace("产品开发", "").replace("设计", "").replace("工作经验", "").replace("选型", "").replace("开发", "").replace("研发", "").replace("专家", "").replace("产品", "").replace("技术文档", "").replace("行业经验", "").replace("销售任务", "").replace("流程", "").replace("工作职责", "")
                if search_tag:
                    search_tags_new.append(search_tag)

            delete_tags = []
            for i in search_tags_new:
                for j in search_tags_new:
                    if (i != j) and (i in j):
                        delete_tags.append(i)
            for del_tag in delete_tags:
                if del_tag in search_tags_new:
                    search_tags_new.remove(del_tag)
            work_location = self.extract_resume.extract_work_location(work_location)
            gender = self.extract_resume.extract_gender(gender)
            degree = self.extract_resume.extract_degree(degree)
            major = self.extract_resume.extract_major(major)
            min_work_year, max_work_year = self.extract_resume.extract_work_year(work_year)
            # 修改search_tags
            # print(f"tags: {search_tags}\n tags_new: {search_tags_new}")
            # if index_ <= 5:
            #     input_tags = input("search tags:")
            #     search_tags_new = input_tags.replace("'", "").replace(" ", "").split(",")
            #     index_ = int(input("index: "))

            self.make_boss_position(position_name, search_tags_new, work_location, gender, degree, major, min_work_year, max_work_year)
            self.make_liepin_position(position_name, search_tags_new, work_location, gender, degree, major, min_work_year, max_work_year)
            self.make_zhilian_position(position_name, search_tags_new, work_location, gender, degree, major, min_work_year, max_work_year)
            self.make_job51_position(position_name, search_tags_new, work_location, gender, degree, major,min_work_year, max_work_year)

        # local id: 64a1419c9c413262f802dcea
        self.update_db("64a14d5fad346952a2b68c0e", "boss", self.boss_task_dict)
        self.update_db("64a14d5fad346952a2b68c0e", "liepin", self.liepin_task_dict)
        self.update_db("64a14d5fad346952a2b68c0e", "zhilian", self.zhilian_task_dict)
        self.update_db("64a14d5fad346952a2b68c0e", "job51", self.job51_task_dict)


class CrawlException:
    @staticmethod
    def get_image_dimensions_from_binary(image_content):
        try:
            # 创建字节流对象
            image_stream = io.BytesIO(image_content)
            # 打开图像
            with Image.open(image_stream) as img:
                width, height = img.size
                width = int(width) / 2
                height = (int(height)-40) / 2
                return width, height
        except Exception as e:
            print("发生错误:", str(e))

    @staticmethod
    def get_coordinate(image_content):
        base64_img = base64.b64encode(image_content).decode('utf-8')
        coordinate_list = []
        r = requests.post("http://103.39.226.205:33976/runtime/text/invoke", json={
            "project_name": "geetest3_icon_sim",
            "image": base64_img,
            "token": "08011010",
        })
        resp_json = r.json()
        print(f"resp_json: {resp_json}")
        resp_status = resp_json.get("success")
        if resp_status:
            data = resp_json.get("data")
            coordinate_list = data.split("|")
        return coordinate_list

    @staticmethod
    def boss_verify_slider(driver, cookies):
        driver.maximize_window()
        driver.get('https://www.zhipin.com/web/user/?intent=1&ka=header-boss')
        for key, value in cookies.items():
            driver.add_cookie({
                "name": key,
                "value": value,
            })
        driver.get('https://www.zhipin.com/web/chat/search')
        ToolBox.random_sleep(10)
        log.info(driver.current_url)
        if "暂时被限制访问" in driver.page_source:
            return False
        ToolBox.click_button(driver, '//*[@class="page-verify-slider"]//button')
        driver.implicitly_wait(300)

        # 使用 ActionChains
        if ToolBox.is_element_loaded(driver, '//*[@class="geetest_window"]//div[@class="geetest_item geetest_big_item"]'):
            ToolBox.random_sleep(120)
            code_img_ele = driver.find_element(By.XPATH, '//*[@class="geetest_window"]//div[@class="geetest_item geetest_big_item"]')
            page_source = driver.page_source
            sub_img = re.findall(r'https://static.geetest.com/captcha_v3/batch/v3/(.*?)jpg', page_source)[-1]
            captcha_img = f"https://static.geetest.com/captcha_v3/batch/v3/{sub_img}jpg"
            print(captcha_img)
            image_content = requests.get(captcha_img).content
            width, height = CrawlException.get_image_dimensions_from_binary(image_content)
            coordinate_list = CrawlException.get_coordinate(image_content)
            for coordinate in coordinate_list:
                x = int(coordinate.split(",")[0])
                y = int(coordinate.split(",")[1])
                x_offset = x - width
                y_offset = y - height
                print(f"{x_offset}  {y_offset}")
                ActionChains(driver).move_to_element_with_offset(code_img_ele, x_offset, y_offset).click().perform()
                ToolBox.random_sleep(1)
            ToolBox.click_button(driver, '//*[@class="geetest_commit"]//div')
            ToolBox.random_sleep(10)

        # 失败: https://www.zhipin.com/web/user/safe/verify-slider
        # 成功: https://www.zhipin.com/
        current_url = driver.current_url
        driver.quit()
        log.info(f"current_url: {current_url}")
        if current_url == "https://www.zhipin.com/":
            return True
        else:
            return False

    @staticmethod
    def get_resume_tags_info(resp_json, file_name):
        edu_tags = []
        job_tags = []
        proj_tags = []
        content_base = base64.b64encode(resp_json.encode("utf-8")).decode("utf-8")
        name_base = base64.b64encode(file_name.encode("utf-8")).decode("utf-8")

        # 发送 HTTP 请求
        url = "https://test.aconsulting.top/analyseV2"
        data = {"fileName": name_base, "resumeBase": content_base}

        requests.adapters.DEFAULT_RETRIES = 5
        session = requests.session()
        session.keep_alive = False
        headers = {'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json', 'Connection': 'close'}
        try:
            response = session.post(url, json=data, headers=headers)
        except:
            for i in range(5):
                response = session.post(url, headers=headers)
                if response.status_code == 200:
                    break

        if response.status_code != 200:  # 确保返回码是200
            return edu_tags, job_tags, proj_tags
        else:
            resp_json = response.json()
            highlights = resp_json.get("data", {}).get("highlights")
            risks = resp_json.get("data", {}).get("risks")
            high_proj = highlights.get("project")
            high_job = highlights.get("occupation")
            high_edu = highlights.get("education")

            risks_job = risks.get("occupation")
            risks_edu = risks.get("education")

            edu_tags = list(set(high_edu+risks_edu))
            job_tags = list(set(high_job+risks_job))
            proj_tags = high_proj
            return edu_tags, job_tags, proj_tags

    @staticmethod
    def convert_obj_to_str(obj):
        result = ""
        k_v = {
            'name': '姓名',
            'email': '邮箱',
            'phone': '手机号',
            'qq': 'QQ号',
            'weixin': '微信',
            'age': '年龄',
            'gender': '性别',
            'city': '城市',
            'marital_status': '婚姻状态',
            'introduce': '简介',
            'birthday': '出生时间',
            'living_address': '当前所在地',
            'hometown_address': '籍贯',
            'id_card': '身份证号',
            'race': '民族',
            'nationality': '国籍',
            'polit_status': '政治面貌',
            'languages': '语言能力',
            'english_level': '英语水平',
            'computer_level': '计算机水平',
            'blog': '博客/主页地址',
            'work_year': '工作年限',
            'work_start_time': '参加工作时间',
            'work_position': '当前职位',
            'work_company': '当前单位',
            'work_industry': '所处行业',
            'work_status': '在职状态',
            'work_salary': '当前薪资',
            'work_salary_min': '当前月薪(下限)',
            'work_salary_max': '当前月薪(上限)',
            'work_location': '工作地点',
            'work_job_nature': '工作性质',
            'has_oversea_edu': '有否海外留学经历',
            'has_oversea_exp': '有否海外工作经历',
            'grad_time': '毕业时间',
            'college': '毕业学校',
            'college_type': '毕业学校类型',
            'college_rank': '毕业学校排名',
            'college_dept': '毕业院系',
            'major': '所学专业',
            'degree': '学历',
            'recruit': '是否统招',
            'job_intent': '求职意向',
            'expect_job': '期望工作',
            'expect_cpy': '期望工作单位',
            'expect_industry': '期望行业',
            'expect_jlocation': '期望工作地址',
            'expect_salary': '期望薪资',
            'expect_time': '到岗时间',
            'expect_jnature': '期望工作性质',
            'expect_salary_min': '期望薪资下限',
            'expect_salary_max': '期望薪资上限',
            'education_objs': '教育经历',
            'edu_college': '学校名称',
            'start_date': '开始时间',
            'end_date': '结束时间',
            'edu_college_type': '学校类型',
            'edu_college_rank': '学校排名',
            'edu_college_dept ': '院系',
            'edu_major': '专业',
            'edu_recruit': '是否统招',
            'edu_degree': '学历',
            'edu_tags': '学历标签',
            'job_exp_objs': '工作经历',
            'start_date': '开始时间',
            'end_date': '结束时间',
            'job_cpy': '公司',
            'job_position': '职位',
            'job_cpy_nature': '公司性质',
            'job_cpy_size': '公司规模',
            'job_cpy_desc': '公司描述',
            'job_industry': '行业',
            'job_dept': '所在部门',
            'job_nature': '工作性质',
            'job_salary': '薪资',
            'job_location': '工作地点',
            'job_why_leave': '离职原因',
            'job_content': '工作内容',
            'job_tags': '工作标签',
            'proj_exp_objs': '项目经历',
            'start_date': '开始时间',
            'end_date': '结束时间',
            'proj_name ': '项目名称',
            'proj_cpy': '项目所在公司',
            'proj_position': '担任职位',
            'proj_resp': '项目职责',
            'proj_content': '项目内容',
            'proj_tags': '项目标签',
            'training_objs': '培训经历',
            'start_date': '开始时间',
            'end_date': '结束时间',
            'train_org': '培训机构',
            'train_loc': '培训地点',
            'train_cert': '所获证书',
            'train_cont': '培训内容',
            'skills_objs': '技能列表',
            'skills_name': '技能名称',
            'skills_level': '熟练程度',
            'skills_time': '技能使用时间',
            'lang_objs': '语言技能',
            'language_name': '语言名称',
            'language_level': '熟练程度',
            'language_read_write': '读写能力',
            'language_listen_speak': '听说能力',
            'lang_tags': '语言标签',
            'crt_time': '创建时间',
            'job_name': '岗位名称'
        }
        for key, value in obj.items():
            if k_v.get(key):
                key = k_v.get(key)
            else:
                continue
            if isinstance(value, list):
                result += f"{key}\n"
                for item in value:
                    result += CrawlException.convert_obj_to_str(item)
            elif isinstance(value, dict):
                result += CrawlException.convert_obj_to_str(value)
            else:
                result += f"{key} {value}\n"
        return result.strip()


if __name__ == "__main__":
    # uri = "mongodb://localhost:27017/"
    uri = "mongodb://high:invt@172.16.165.95:27017/HrTalent?retryWrites=true&connectTimeoutMS=10000&authSource=HrTalent&authMechanism=SCRAM-SHA-1"

    CrontabFunc.sync_database()
    CrontabFunc.process_log()

    mk_position = MakePosition(uri)
    mk_position.run()

    # cookie_dict = {
    #     "acw_tc" : "2760828d16905060269042613ecf5a002bbd8e8c414f055d7c49e483fa40ca",
    #     "_fmdata" : "DBe3zXJ%2BUkGQRvowuybf7NYSknTSThwAi%2B5bLzkN942CpvNwPiHpz5wLba3BrM9aHXJ75SGyfDOlQ3JgP3zVDA%3D%3D",
    #     "rt" : "279b96cdb9364776bd496c54ce4a1d1c",
    #     "sensorsdata2015jssdkcross" : "%7B%22distinct_id%22%3A%22692024541%22%2C%22first_id%22%3A%2218823c4f61d240-0e15d7afa739a98-26021051-1296000-18823c4f61ec63%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMTg4MjNjNGY2MWQyNDAtMGUxNWQ3YWZhNzM5YTk4LTI2MDIxMDUxLTEyOTYwMDAtMTg4MjNjNGY2MWVjNjMiLCIkaWRlbnRpdHlfbG9naW5faWQiOiI2OTIwMjQ1NDEifQ%3D%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%24identity_login_id%22%2C%22value%22%3A%22692024541%22%7D%2C%22%24device_id%22%3A%2218823c4f61d240-0e15d7afa739a98-26021051-1296000-18823c4f61ec63%22%7D",
    #     "at" : "4581fe11bca7450982878ed5a548a000",
    #     "x-zp-client-id" : "2ededebe-48b5-4490-b7c7-f0e6adcccf8e",
    #     "rd_talent_job_list" : "CC134263690J40435348307",
    #     "_xid" : "wtLHL8m1c1Mfg95jphs8YDQBUTXzeQV9vUqcD1y4X5c%3D",
    #     "c" : "k6cfUGio-1684227328042-a1546f8c8ed6d-2129885519"
    # }

    # db = SpiderTool.get_db(uri)
    # SpiderTool.update_cookie("zhilian", "15592159063", db, cookie_dict)
