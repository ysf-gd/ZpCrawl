# -*- coding: utf-8 -*-

import os
import sys
import time
import random
import hashlib
import requests
import traceback

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import setting
from db.mongodb import MongoDB
from utils.log import log
from utils.tool_utils import ToolBox, SpiderTool, CrawlException
from utils.extract_utils import BossExtract
from utils.login_utils import WebDriverFactory
from utils.wechat_msg import WeChat


def get_resume_md5(geek):
    # 姓名+性别+工作年限+学校+专业+学位+薪资+期望职位+最近职位
    resume_info = geek.get("geekCard")

    name = resume_info.get("name")
    gender = resume_info.get("gender")
    workYear = resume_info.get("workYear")

    eduSchool = resume_info.get("eduSchool")
    eduMajor = resume_info.get("eduMajor")
    highestDegreeName = resume_info.get("highestDegreeName")
    salary = resume_info.get("salary")

    expect_name = geek.get("highlightExpectName")
    work_names = geek.get("highlightWorkNames")

    check_str = f"{name}{gender}{workYear}{eduSchool}{eduMajor}{highestDegreeName}{salary}{expect_name}{work_names}"
    md5hash = hashlib.md5()
    md5hash.update(check_str.encode('utf-8'))
    resume_md5 = md5hash.hexdigest()
    return resume_md5


def get_search_url(task_info, page, job_id):
    sort_type = task_info.get("sort_type")
    keywords = task_info.get("keywords")
    city = task_info.get("city")
    gender = task_info.get("gender")
    experience = task_info.get("experience")
    salary = task_info.get("salary")
    age = task_info.get("age")
    school_level = task_info.get("school_level")
    apply_status = task_info.get("apply_status")
    degree = task_info.get("degree")
    view_resume = task_info.get("view_resume")
    switch_freq = task_info.get("switch_freq")
    activeness = task_info.get("activeness")
    geek_job_requirements = task_info.get("geek_job_requirements")
    city_name = task_info.get("city_name")
    url = f"https://www.zhipin.com/wapi/zpitem/web/boss/search/geeks.json?page={page}&jobId={job_id}&keywords={keywords}&tag=&city={city}&gender={gender}&experience={experience}&salary={salary}&age={age}&schoolLevel={school_level}&applyStatus={apply_status}&degree={degree}&switchFreq={switch_freq}&manageExperience=0&geekJobRequirements={geek_job_requirements}&exchangeResume=0&viewResume={view_resume}&firstDegree=0&queryAnd=0&companyNamesForHunter=&companySearchTypeForHunter=0&source=12&intentType=&defaultCondition=2&filterParams=%7B%22sortType%22:{sort_type},%22region%22:%7B%22cityCode%22:%22-1%22,%22cityName%22:%22{city_name}%22,%22areas%22:[]%7D,%22manageExperience%22:0%7D&cityCodeStr=&activeness={activeness}&select=true&_={int(time.time() * 1000)}"
    return url


class BossSpider:
    def __init__(self, arg, **kwargs):
        self.status = None
        self.dict_info = None
        self._id = ""
        self.job_id = ""
        self.zp_url = ""
        self.act_user = ""
        self.plt_name = "boss"
        self.count = 0
        self.max_count = 0
        self.retry_count = 0
        self.headers = {}
        self.task_dict = {}
        self.act_cookie = {}
        self.account_list = []
        self.detail_referer = ""
        self.search_referer = ""
        self.task_run_tag = False
        self.resume_url = "https://www.zhipin.com/web/chat/search"

        self.wx = WeChat()
        self.system = arg.system
        self.plt_info = setting.SYSTEM.get(self.system)
        self.db_url = self.plt_info.get("url")
        self.database = self.plt_info.get("database")
        self.position = self.plt_info.get("position")
        self.crawl_info = self.plt_info.get("crawl_info")
        self.resume_info = self.plt_info.get("resume_info")
        self.db = MongoDB(url=self.db_url, db=self.database)

        self.file_tag = setting.BOSS_TAG
        self.file_path = setting.WIN_PATH if self.system == "win" else setting.LINUX_PATH

        self.set_headers()
        self.init_crawl_info()

    def set_headers(self):
        self.headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-HK,zh;q=0.9",
            "Connection": "keep-alive",
            "Host": "www.zhipin.com",
            "Referer": "https://www.zhipin.com/web/user/?mode=app",
            "sec-ch-ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Upgrade-Insecure-Requests": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36"
        }

    def init_crawl_info(self):
        crawl_info_list = self.db.find(coll_name=self.crawl_info, limit=1)
        crawl_info_dict = crawl_info_list[0] if crawl_info_list else {}
        self._id = crawl_info_dict.get('_id')
        self.task_dict = crawl_info_dict.get(self.plt_name).get("position")
        self.max_count = crawl_info_dict.get(self.plt_name).get("max_count")
        self.account_list = crawl_info_dict.get(self.plt_name).get("account")

        self.zp_url = crawl_info_dict.get(self.plt_name).get("zp_url")
        self.search_referer = crawl_info_dict.get(self.plt_name).get("search_referer")
        self.detail_referer = crawl_info_dict.get(self.plt_name).get("detail_referer")

    def get_zp_token(self):
        resp = requests.get(url=self.zp_url, headers=self.headers, cookies=self.act_cookie)
        token = resp.json().get("zpData").get("token")
        # log.info(f"token 请求: {resp.json()}")
        return token

    def verify_slider(self):
        driver_path = setting.WEBDRIVER.get("driver_path")
        browser_type = setting.WEBDRIVER.get("browser_type")
        debug_address = setting.WEBDRIVER.get("debug_address")

        factory = WebDriverFactory(browser_type, self.system, driver_path, debug_address, headless=True)
        # factory = WebDriverFactory(browser_type, "win", driver_path, debug_address, headless=False)
        driver = factory.get_driver()
        flag = CrawlException.boss_verify_slider(driver, self.act_cookie)
        log.info(f"verify slider flag: {flag}")
        return flag

    def get_detail_info(self, security_id, segs, lid):
        resp_json = {}
        self.headers['Referer'] = self.detail_referer
        url = f"https://www.zhipin.com/wapi/zpitem/web/boss/search/geek/info?securityId={security_id}&segs={segs}&lid={lid}"
        url = url.encode('utf-8')

        try:
            resp = requests.get(url, headers=self.headers, cookies=self.act_cookie)
            resp_json = resp.json()
            message = resp_json.get("message")
            code_ = resp_json.get("code")

            self.count += 1
            if code_ != 0:
                self.status = False
                SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                prompt_info = f"{self.plt_name}：账户{self.act_user}获取详情失败，message: {message}"
                self.wx.send_message(prompt_info)
                return False, resp_json
        except Exception as e:  # 这里异常为账号暂时限制访问，只跳出当前账号，不更新数据库中账号状态。
            self.status = False
            error_message = traceback.format_exc()
            log.info(f"traceback error info: {error_message}\nstatus code: {resp.status_code}")

        SpiderTool.update_count(self.db, self.plt_name, self.crawl_info, self.act_user, self.count, self._id)
        return True, resp_json

    def extract_resume_list(self, job_name, resume_list, segs, page):
        for resume in resume_list:
            geek_card = resume.get("geekCard")

            lid = geek_card.get("lid")
            security_id = geek_card.get("securityId")
            geek_md5_2 = str(geek_card.get("expectId"))

            geek_md5_1 = get_resume_md5(resume)

            # 判断新增简历是否为已有简历
            check_count = SpiderTool.check_id(self.resume_info, self.db, None, geek_md5_1, geek_md5_2=geek_md5_2)
            if check_count == 1: continue

            # 获取简历详情数据
            detail_status, info = self.get_detail_info(security_id, segs, lid)
            if not detail_status: return

            file_name = SpiderTool.save_to_file(job_name, info, self.file_path, self.file_tag)
            data_info = BossExtract.extract_info(info, None, file_name, job_name)
            data_info["resume_url"] = self.resume_url
            data_info["geek_md5"] = geek_md5_2
            SpiderTool.save_to_db(data_info, self.resume_info, self.db)

            if not self.status: return
            time.sleep(random.randint(40, 70))
        # 更新岗位状态中的页数
        SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs=None, total_count=None, page=page)

    def get_resumes(self, job_name, task_info, page):
        segs = ""
        resume_list = []
        total_count = -1

        # 设置请求参数
        zp_token = self.get_zp_token()
        url = get_search_url(task_info, page, self.job_id)
        self.headers['Referer'] = self.search_referer
        self.headers['zp_token'] = zp_token
        self.act_cookie['zp_token'] = zp_token

        # resumes请求
        while self.status:
            resp = requests.get(url, headers=self.headers, cookies=self.act_cookie)
            resp_json = resp.json()
            message = resp_json.get("message")
            status_code = resp_json.get("code")

            if status_code == 0:  # 请求成功
                zp_data = resp_json.get("zpData")
                segs = zp_data.get("segs")
                resume_list = zp_data.get("geeks")
                total_count = zp_data.get("totalCount")
                if page < 3:
                    # 更新岗位状态（平台分词、总数、页数）
                    SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs, total_count, page)
                if page == 2 and total_count >= 800:
                    self.task_run_tag = False
                break
            elif status_code == 5004:  # 行为异常，两种情况（1.验证后继续 2.固定时间后继续）
                flag = self.verify_slider()
                if not flag:
                    self.status = False
                prompt_info = f"{self.plt_name}：账户{self.act_user}存在异常访问行为，job_name：{job_name}，第{page}页"
                self.wx.send_message(prompt_info)
            else:  # 失败
                self.status = False
                SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                prompt_info = f"{self.plt_name}：账户{self.act_user}获取列表失败，job_name：{job_name}，第{page}页"
                self.wx.send_message(prompt_info)
        log.info(f"resumes请求: job_name:{job_name}\npage:{page}\nsearch_keys:{segs}\ncount:{self.count}\ntotal_count:{total_count}\nmessage: {message}")
        return resume_list, segs

    def next_page_resume(self, job_name, task_info, page):
        while True:
            # 获取列表数据
            resume_list, segs = self.get_resumes(job_name, task_info, page)

            if not self.status: return
            if self.task_run_tag: return
            if not resume_list: return

            # 提取简历列表信息
            self.extract_resume_list(job_name, resume_list, segs, page)
            if not self.status: return
            if self.task_run_tag: return

            if self.count >= self.max_count:
                SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                self.status = False
                prompt_info = f"{self.plt_name}：账户{self.act_user}超过最大数量，{self.count}"
                log.info(prompt_info)
                self.wx.send_message(prompt_info)

            if not self.status: return

            if page >= 7: return
            page += 1

    def request_task(self, job_name, task_list, page):
        for task_info in task_list:
            self.task_run_tag = False  # 任务状态

            self.next_page_resume(job_name, task_info, page)
            if not self.status: return
            if self.task_run_tag: continue  # 跳过本次任务，进行下次任务

    def tasks(self):
        for job_name, task_list in self.task_dict.items():
            position_status, page = SpiderTool.get_position_info(self.db, self.plt_name, self.crawl_info, job_name)
            if position_status: continue

            count_ = self.count
            self.request_task(job_name, task_list, page)
            self.dict_info[job_name] = self.count - count_

            if not self.status: return
            if self.task_run_tag: continue

            # 更新岗位状态status为True
            SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name)
            log.info(f"{job_name}抓取完成! {self.count} {self.status} {self.task_run_tag}")

    def run(self):
        self.wx.send_message(f"{self.plt_name}：抓取开始")
        for account_info in self.account_list:
            self.dict_info = {}
            self.count = account_info.get('count')
            self.retry_count = account_info.get('retry_count')
            self.act_user = account_info.get("user")
            self.act_cookie = account_info.get("cookies")
            self.status = account_info.get("status")
            log.info(f"\nuser:{self.act_user}\nstatus:{self.status}\ncount:{self.count}")

            if not self.act_user: continue
            # 退出当前账号两种情况
            if not self.status: continue  # 账号状态为False
            if self.count >= self.max_count: continue  # 账号抓取数大于限额

            self.tasks()
            self.wx.send_message(f"{self.plt_name}：账户{self.act_user}抓取完成，账户状态{self.status}，当日累计抓取{self.count}，抓取信息：{self.dict_info}")
        self.wx.send_message(f"{self.plt_name}：抓取完成")


if __name__ == "__main__":
    args = ToolBox.init_arg_parse()
    boss_spider = BossSpider(args)
    boss_spider.run()
