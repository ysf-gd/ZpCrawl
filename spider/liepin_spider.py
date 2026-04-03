# -*- coding: utf-8 -*-
import os
import sys
import json
import time
import random
import hashlib
import requests
from bson import ObjectId

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import setting
from db.mongodb import MongoDB
from utils.log import log
from utils.tool_utils import ToolBox, SpiderTool
from utils.extract_utils import LpExtract
from utils.login_utils import WebDriverFactory, LiepinHrLogin
from utils.wechat_msg import WeChat


def get_resume_md5(resume_info):
    # 姓名+英文姓名+性别+生日年份+最近公司+最近岗位名称+进入公司时间+最近学校+入学时间+专业
    simple_resume_info = resume_info.get("simpleResumeForm")
    name = simple_resume_info.get("resName")
    en_name = simple_resume_info.get("resEname")
    gender = simple_resume_info.get("resSex")
    birth_year = simple_resume_info.get("resBirthYear")

    work_exps = simple_resume_info.get("workExpFormList")
    company_name = ""
    job_title = ""
    work_start_time = ""
    if work_exps:
        for work in work_exps:
            company_name += work.get("rwCompname")
            job_title += work.get("rwTitle")
            work_start_time += work.get("rwStart")

    edu_exps = simple_resume_info.get("eduExpForms")
    school_name = ""
    school_start_time = ""
    special = ""
    if edu_exps:
        for edu in edu_exps:
            school_name += edu.get("red_school")
            school_start_time += edu.get("red_start")
            special += edu.get("red_special")

    check_str = f"{name}{en_name}{gender}{birth_year}{company_name}{job_title}{work_start_time}{school_name}{school_start_time}{special}"
    md5hash = hashlib.md5()
    md5hash.update(check_str.encode('utf-8'))
    resume_md5 = md5hash.hexdigest()
    return resume_md5


class lpSpider:
    def __init__(self, init_arg, *args, **kwargs):
        self._id = ""
        self.act_user = ""
        self.plt_name = "liepin"
        self.work_url = ""
        self.search_url = ""
        self.detail_url = ""
        self.count = 0
        self.max_count = 0
        self.retry_count = 0
        self.headers = {}
        self.task_dict = {}
        self.act_cookie = {}
        self.account_list = []
        self.task_run_tag = False
        self.account_run_tag = False

        self.wx = WeChat()
        self.system = "linux"  # init_arg.system
        self.plt_info = setting.SYSTEM.get(self.system)
        self.db_url = self.plt_info.get("url")
        self.database = self.plt_info.get("database")
        self.position = self.plt_info.get("position")
        self.crawl_info = self.plt_info.get("crawl_info")
        self.resume_info = self.plt_info.get("resume_info")
        self.db = MongoDB(url=self.db_url, db=self.database)

        self.file_tag = setting.ZHILIAN_TAG
        self.file_path = setting.WIN_PATH if self.system == "win" else setting.LINUX_PATH

        self.set_headers()
        self.init_crawl_info()

    def set_headers(self):
        self.headers = {
            "Host": "api-h.liepin.com",
            "Connection": "keep-alive",
            "Content-Length": "1742",
            "sec-ch-ua": '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
            "X-Fscp-Version": "1.1",
            "X-Fscp-Fe-Version": "",
            "X-XSRF-TOKEN": "8TEw5CpdRuus1DQLfmsMDw",
            "X-Fscp-Std-Info": '{"client_id": "40095"}',
            "sec-ch-ua-mobile": "?0",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json, text/plain, */*",
            "X-Requested-With": "XMLHttpRequest",
            "X-Fscp-Trace-Id": "4e50f378-f6bf-4a04-84be-ab110ed27123",
            "X-Client-Type": "web",
            "sec-ch-ua-platform": "Windows",
            "Origin": "https://h.liepin.com",
            "Sec-Fetch-Site": "same-site",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://h.liepin.com/",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-HK,zh;q=0.9,en;q=0.8",
        }

    def init_crawl_info(self):
        crawl_info_list = self.db.find(coll_name=self.crawl_info, limit=1)
        crawl_info_dict = crawl_info_list[0] if crawl_info_list else {}
        self._id = crawl_info_dict.get('_id')
        self.task_dict = crawl_info_dict.get(self.plt_name).get("position")
        self.max_count = crawl_info_dict.get(self.plt_name).get("max_count")
        self.account_list = crawl_info_dict.get(self.plt_name).get("account")

        self.work_url = crawl_info_dict.get(self.plt_name).get("work_url")
        self.search_url = crawl_info_dict.get(self.plt_name).get("search_url")
        self.detail_url = crawl_info_dict.get(self.plt_name).get("detail_url")

    def get_account(self, lp_info):
        self.act_user = ""
        self.act_pwd = ""
        self.act_cookie = ""
        account_list = lp_info.get("account")
        for account in account_list:
            act_user = account.get("user")
            status = lp_info.get("user_info").get(act_user).get("status")
            if status:
                self.act_user = act_user
                self.act_pwd = account.get("pwd")
                self.act_cookie = account.get("cookies")

    def get_work_info(self, detail_url, segs):
        str_new = detail_url[detail_url.find("?")+1:]
        str_spt = str_new.split("&")
        hlkey = f"{segs}"
        res_id_encode = None
        job_title_code = None
        for spt in str_spt:
            spt_pre = spt.split("=")[0]
            spt_suf = spt.split("=")[1]
            if spt_pre == "res_id_encode":
                res_id_encode = spt_suf
            if spt_pre == "jobtitleCode":
                job_title_code = spt_suf
        data = {
            "searchHiliteKeys": hlkey.replace("'", '"').replace(", ", ","),
            "v": "1.4",
            "r": "be32ebe32eb6",
            "resIdEncode": res_id_encode,
            "code": job_title_code
        }

        resp = requests.post(url=self.work_url, data=data, headers=self.headers, cookies=self.act_cookie)
        resp_json = resp.json()
        status_code = resp_json.get("flag")
        message = resp_json.get("msg")

        if status_code == 1:
            return True, resp_json
        else:
            self.status = False
            SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
            prompt_info = f"{self.plt_name}：账户{self.act_user}获取详情失败，message：{message}"
            self.wx.send_message(prompt_info)
            return False, resp_json

    def get_detail_info(self, detail_url, segs):
        data_str = ""
        str_new = detail_url[detail_url.find("?")+1:]
        str_spt = str_new.split("&")
        res_id_encode = None
        for spt in str_spt:
            spt_pre = spt.split("=")[0]
            spt_suf = spt.split("=")[1]
            if spt_pre == "res_id_encode":
                res_id_encode = spt_suf
            data_str += f'"{spt_pre}":"{spt_suf}",'
        data_str += f'"searchHiliteKeys":{segs},'
        data_str = "{" + data_str + f'"resIdEncode":"{res_id_encode}"' + "}"
        data_str = data_str.replace("'", '"').replace(", ", ",")
        data = {"paramForm": data_str}

        resp = requests.post(url=self.detail_url, data=data, headers=self.headers, cookies=self.act_cookie)
        resp_json = resp.json()
        status_code = resp_json.get("flag")
        message = resp_json.get("msg")
        self.count += 1
        SpiderTool.update_count(self.db, self.plt_name, self.crawl_info, self.act_user, self.count, self._id)

        if status_code == 1:
            return True, resp_json
        else:
            self.status = False
            SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
            prompt_info = f"{self.plt_name}：账户{self.act_user}获取详情失败，message：{message}"
            self.wx.send_message(prompt_info)
            return False, resp_json

    def save_cookies(self, cookie_dict):
        crawl_info = self.plt_info.get("crawl_info")
        query = {f"{self.plt_name}.account.user": self.act_user}
        documents = self.db.find(coll_name=crawl_info, condition=query, limit=1)
        document = documents[0]
        if document:
            # 获取用户所在的 account 列表
            accounts = document[self.plt_name]["account"]
            # 查找对应的账号
            for account in accounts:
                if account["user"] == self.act_user:
                    # 更新用户的 cookies
                    account["cookies"] = cookie_dict
                    # 更新文档
                    self.db.update(crawl_info, document, query)
                    break

    def make_cookeis(self):
        browser_type = setting.WEBDRIVER.get("browser_type")
        driver_path = setting.WEBDRIVER.get("driver_path")
        debug_address = setting.WEBDRIVER.get("debug_address")

        factory = WebDriverFactory(browser_type, self.system, driver_path, debug_address, headless=True)
        # factory = WebDriverFactory(browser_type, "win", driver_path, debug_address, headless=False)
        driver = factory.get_driver()
        log.info(driver)

        lphr = LiepinHrLogin(driver, self.act_user, self.act_pwd)
        cookie_list = lphr.get_cookies()
        driver.quit()

        cookie_dict = {}
        for cookie in cookie_list:
            ck_name = cookie["name"]
            ck_val = cookie["value"]
            cookie_dict[ck_name] = ck_val
        log.info(cookie_dict)
        self.act_cookie = cookie_dict
        self.save_cookies(cookie_dict)

    def extract_resume_list(self, job_name, resume_list, segs, page):
        for resume_ in resume_list:
            resume_id = resume_.get("simpleResumeForm").get("resIdEncode")
            detail_url = resume_.get("detailUrl")
            user_id = resume_.get("usercIdEncode")

            geek_md5 = get_resume_md5(resume_)
            # 判断新增简历是否为已有简历
            check_count = SpiderTool.check_id(self.resume_info, self.db, resume_id, geek_md5, None, user_id)
            if check_count == 1: continue

            detail_status, base_info = self.get_detail_info(detail_url, segs)
            if not detail_status: return
            work_status, work_info = self.get_work_info(detail_url, segs)
            if not work_status: return
            info = {
                "base_info": base_info,
                "work_info": work_info
            }

            file_name = SpiderTool.save_to_file(job_name, info, self.file_path, self.file_tag)
            data_info = LpExtract.extract_info(base_info, work_info, resume_id, file_name, job_name)
            data_info["geek_md5"] = geek_md5
            SpiderTool.save_to_db(data_info, self.resume_info, self.db)

            if self.status: return
            time.sleep(random.randint(20, 60))
        SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs=None, total_count=None, page=page)

    def get_resumes(self, job_name, task_info, page):
        segs = ""
        resume_list = []
        self.status = False
        while self.retry_count:
            self.retry_count -= 1

            # resumes请求
            resp = requests.post(url=self.search_url, data=task_info, headers=self.headers, cookies=self.act_cookie)
            resp_json = resp.json()
            message = resp_json.get("msg")

            log.info(f"page: {page} job_name: {job_name} count:{self.count} 错误信息: {message}")
            if not message:  # 成功
                self.status = True
                self.retry_count = 3
                data = resp_json.get("data")
                resume_list = data.get("resList")
                total_count = data.get("totalCnt")
                segs = data.get("highLightKey")
                if page < 3:
                    SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs, total_count, page)
                if page == 2 and total_count >= 800:
                    self.task_run_tag = False
                log.info(f"resumes请求: job_name:{job_name}\npage:{page}\nsearch_keys:{segs}\ncount:{self.count}\ntotal_count:{total_count}")
                return resume_list, segs
            elif "信息已过期" in message:
                self.make_cookeis()
            elif "其他设备登录" in message:
                self.make_cookeis()
            else:
                SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                prompt_info = f"{self.plt_name}：账户{self.act_user}获取列表失败，job_name：{job_name}，第{page}页，剩余重试次数{self.retry_count}，message{message}，resp_json: {resp_json}"
                self.wx.send_message(prompt_info)
                return resume_list, segs
        return resume_list, segs

    def next_page_resume(self, job_name, task_info, page):
        task_info["searchParamsInputVo"] = task_info.get("searchParamsInputVo").replace(f'curPage":0,', f'curPage":{page},')
        while True:
            search_params = task_info.get("searchParamsInputVo")
            page = int(json.loads(search_params).get("curPage"))

            # 获取列表数据
            resume_list, segs = self.get_resumes(job_name, task_info, page)

            if not self.status: return
            if self.task_run_tag: return
            if not resume_list: return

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

            if page >= 10: return
            task_info["searchParamsInputVo"] = search_params.replace(f'curPage":{page},', f'curPage":{page+1},')

    def request_task(self, job_name, task_list, page):
        for task_info in task_list:
            self.task_run_tag = False

            self.next_page_resume(job_name, task_info, page)
            if not self.status: return
            if self.task_run_tag: continue

    def tasks(self):
        for job_name, task_list in self.task_dict.items():
            position_status, page = SpiderTool.get_position_info(self.db, self.plt_name, self.crawl_info, job_name)
            if page == 1: page = 0
            if position_status: continue

            count_ = self.count
            self.request_task(job_name, task_list, page)
            self.dict_info[job_name] = self.count - count_

            if not self.status: return
            if self.task_run_tag: continue

            SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name)
            log.info(f"{job_name}抓取完成! {self.count} {self.status} {self.task_run_tag}")

    def run(self):
        self.wx.send_message(f"{self.plt_name}：抓取开始")
        for account_info in self.account_list:
            self.dict_info = {}
            self.count = account_info.get('count')
            self.retry_count = account_info.get('retry_count')
            self.act_user = account_info.get("user")
            self.act_pwd = account_info.get("pwd")
            self.act_cookie = account_info.get("cookies")
            self.status = account_info.get("status")
            log.info(f"\nuser:{self.act_user}\nstatus:{self.status}\ncount:{self.count}")

            if not self.act_user: continue
            if not self.status: continue
            if self.count >= self.max_count: continue

            self.tasks()
            self.wx.send_message(f"{self.plt_name}：账户{self.act_user}抓取完成，账户状态{self.status}，当日累计抓取{self.count}，抓取信息：{self.dict_info}")
        self.wx.send_message(f"{self.plt_name}：抓取完成")


if __name__ == "__main__":
    # 初始化参数
    args = ToolBox.init_arg_parse()
    lp_spider = lpSpider(args)
    lp_spider.run()
