# coding:utf-8

import os
import sys
import json
import time
import hashlib
import requests
import random
from requests.exceptions import ConnectionError

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import setting
from db.mongodb import MongoDB
from utils.log import log
from utils.extract_utils import Job51Extract
from utils.tool_utils import ToolBox, SpiderTool
from utils.login_utils import WebDriverFactory, job51login
from utils.wechat_msg import WeChat

requests.adapters.DEFAULT_RETRIES = 5
requests.packages.urllib3.disable_warnings()


class job51Spider:
    def __init__(self, init_arg):
        self._id = ""
        self.act_user = ""
        self.plt_name = "job51"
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

        self.file_tag = setting.JOB51_TAG
        self.file_path = setting.WIN_PATH if self.system == "win" else setting.LINUX_PATH

        self.set_headers()
        self.init_crawl_info()

        self.session = requests.session()
        self.session.keep_alive = False

    def set_headers(self):
        self.headers = {
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Length": "1179",
            "Content-Type": "application/json",
            "Host": "ehirej.51job.com",
            "Origin": "https://ehire.51job.com",
            "Pragma": "no-cache",
            "Referer": "https://ehire.51job.com/",
            "Sec-Fetch-Dest": "empty", "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-site",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
            # "accesstoken": self.accessToken,  # 重要
            # "guid": self.guid,
            "partner": "",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "terminalType": "0", "version": "1.0.0"
        }

    def init_crawl_info(self):
        crawl_info_list = self.db.find(coll_name=self.crawl_info, limit=1)
        crawl_info_dict = crawl_info_list[0] if crawl_info_list else {}
        self._id = crawl_info_dict.get('_id')
        self.task_dict = crawl_info_dict.get(self.plt_name).get("position")
        self.max_count = crawl_info_dict.get(self.plt_name).get("max_count")
        self.account_list = crawl_info_dict.get(self.plt_name).get("account")

    def get_resume_md5(self, resume_info):
        # 姓名+性别+工作年限+学校+专业+学位+期望薪资+期望职位+最近工作公司+最近职位
        baseInfo = resume_info['baseInfo']
        user_name = baseInfo.get('userName')
        gender = baseInfo.get('sexStr')
        work_years = baseInfo.get('workYearStr')

        edu_name = baseInfo.get("topSchoolName")
        major_name = baseInfo.get("topMajorStr")
        degree_name = baseInfo.get("topDegreeStr")

        expect_salary = resume_info["resumeExpectInfo"]['expectSalary']
        expect_job = resume_info['resumeExpectInfo']['expectWorkFuncStr']

        company_name = resume_info['recentWorkInfo']['recentCompany']
        job_title = resume_info['recentWorkInfo']['recentPosition']

        check_str = f'{user_name}{gender}{work_years}{edu_name}{major_name}{degree_name}{expect_salary}{expect_job}{company_name}{job_title}'
        md5hash = hashlib.md5()
        md5hash.update(check_str.encode('utf-8'))
        resume_md5 = md5hash.hexdigest()
        return resume_md5

    def save_cookies(self, cookie_dict):
        crawl_info = self.plt_info.get("crawl_info")
        query = {"job51.account.user": self.act_user}
        documents = self.db.find(
            coll_name=crawl_info, condition=query, limit=1)
        document = documents[0]
        if document:
            # 获取用户所在的 account 列表
            accounts = document["job51"]["account"]
            # 查找对应的账号
            for account in accounts:
                if account["user"] == self.act_user:
                    # 更新用户的 cookies
                    account["cookies"] = cookie_dict
                    # 更新文档
                    self.db.update(crawl_info, document, query)
                    break

    def make_cookies(self):
        browser_type = setting.WEBDRIVER.get("browser_type")
        driver_path = setting.WEBDRIVER.get("driver_path")
        debug_address = setting.WEBDRIVER.get("debug_address")
        factory = job51login(browser_type, self.system,
                             driver_path, debug_address, headless=True)
        # factory = job51login(browser_type, "win",
        #                      driver_path, debug_address, headless=False)
        factory.get_driver()
        login_tag, token, guid = factory.login(self.act_user, self.login, self.pwd)
        log.info(f"login_tag: {login_tag}  token: {token}  guid: {guid}")
        if login_tag == 1:
            self.accessToken = token if token else ""
            self.headers["guid"] = guid
            self.headers["accesstoken"] = token

            self.act_cookie = {"accessToken": token, "guid": guid}
            # cookie_dict = {"accessToken": "AEABBCB6356A45CB9C56CC22249BBFFF", "guid": "77b78c1393ac8de59adb2c43f2089c48"}
            self.save_cookies(self.act_cookie)
        return login_tag

    def set_sign(self, data, accessToken):
        fixedvalue = "sfhVda5dsmZf"
        datadic = (sorted(data.items(), key=lambda e: e[0]))
        datadicstr = ''
        for i in datadic:
            if i[1] != '':
                datadicstr += str(i[1])
        if accessToken:
            prestr = accessToken + datadicstr + fixedvalue
        else:
            prestr = datadicstr + fixedvalue

        hl = hashlib.md5()
        hl.update(prestr.encode(encoding='utf-8'))
        md5_pre = hl.hexdigest()

        hl1 = hashlib.md5()
        hl1.update(md5_pre.encode(encoding='utf-8'))
        md5 = hl1.hexdigest()

        data['sign'] = md5
        return data

    def get_detail_info(self, task_info, resume):
        resumeid = resume['encryptUserId']
        url = 'https://ehirej.51job.com/resumedtl/getresume'
        data = {
            "resume_id": resumeid,
            "job_id": "",
            "request_id": "",
            "lan": "c",
            "key_word": task_info['keyword'],
            "resume_recommend_type": "0",
            "pageUrl": "https://ehire.51job.com/Revision/talent/resume/detail",
            "fromPageUrl": "https://ehire.51job.com/Revision/talent/search",
            "webId": "3",
            "userType": "0",
            "timestamp": round(time.time())
        }
        data = self.set_sign(data, self.accessToken)

        while self.retry_count >= 1:
            try:
                resp = self.session.post(url, json.dumps(data), headers=self.headers, verify=False)
                resp_json = resp.json()
                message = resp_json.get("msg")
                status_code = resp_json.get("code")
                resp_data = resp_json.get("data")
                self.count += 1
                SpiderTool.update_count(self.db, self.plt_name, self.crawl_info, self.act_user, self.count, self._id)

                if status_code == "200":  # 成功
                    return True, resp_data
                else:  # 失败
                    self.status = False
                    SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                    prompt_info = f"{self.plt_name}：账户{self.act_user}获取详情失败"
                    self.wx.send_message(prompt_info)
                    return False, resp_data
            except ConnectionError as e:
                log.info(f"connectionError: {e}")
                self.retry_count -= 1
            finally:
                ToolBox.random_sleep(10)
        self.status = False
        return False, {}

    def extract_resume_list(self, job_name, resume_list, segs, task_info, page):
        for resume in resume_list:
            resume_id = resume['encryptUserId']

            geek_md5 = self.get_resume_md5(resume)
            # 判断新增简历是否为已有简历
            check_count = SpiderTool.check_id(self.resume_info, self.db, resume_id, geek_md5)
            if check_count == 1: continue

            # 获取简历详情数据
            detail_status, info = self.get_detail_info(task_info, resume)
            if not detail_status: return

            file_name = SpiderTool.save_to_file(job_name, info, self.file_path, self.file_tag)
            data_info = Job51Extract.extract_info(info, file_name, job_name)
            data_info["geek_md5"] = geek_md5
            SpiderTool.save_to_db(data_info, self.resume_info, self.db)

            if not self.status: return
            time.sleep(random.randint(20, 60))
        SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs=None, total_count=None, page=page)

    def get_resumes(self, job_name, task_info, page):
        segs = ""
        resume_list = []
        self.status = False
        url = 'https://ehirej.51job.com/resume/search/talent_hunt_resume'
        while self.retry_count:
            self.retry_count -= 1
            self.headers["accesstoken"] = self.accessToken
            self.headers["guid"] = self.act_cookie.get("guid")
            data = {
                "keyword": task_info['keyword'],
                "keywordType": "0",
                "checkSearch": 1,
                "jobId": "",
                "pageIndex": page,
                "pageSize": 50,
                "expectJobArea": task_info['expectJobArea'],
                "isExpectJobArea": "",
                "jobName": "",
                "onlyCurJobName": "",
                "workFunc": "",
                "onlyCurWorkFunc": "",
                "industry": "",
                "onlyCurIndustry": "",
                "degreeFrom": task_info['degreeFrom'],
                "degreeTo": task_info['degreeTo'],
                "isGraduateType": "",
                "is985": "",
                "is211": "",
                "isDoubleFirst": "",
                "isFullTime": "",
                "isOverseasEdu": "",
                "ageFrom": task_info['ageFrom'],
                "ageTo": task_info['ageTo'],
                "workYearFrom": task_info['workYearFrom'],
                "workYearTo": task_info['workYearTo'],
                "isOverseasWork": "",
                "area": "",
                "expectFunc": task_info['expectFunc'],
                "expectSalaryFrom": "",
                "expectSalaryTo": "",
                "companyName": "",
                "isLastCompany": "",
                "graduateSchool": "",
                "major": task_info['major'],
                "expectIndustry": "",
                "changeWorkCountFrom": task_info['changeWorkCountFrom'],
                "changeWorkCountTo": task_info['changeWorkCountTo'],
                "recentWorkTimeFrom": "",
                "recentWorkTimeTo": "",
                "avgWorkTimeFrom": "",
                "avgWorkTimeTo": "",
                "graduateFrom": task_info['graduateFrom'],
                "graduateTo": task_info['graduateTo'],
                "forLang": "",
                "forLangAbility": "",
                "resumeActiveDate": task_info['resumeActiveDate'],
                "chkHasPic": "",
                "chkUnreadResume": task_info['chkUnreadResume'],
                "chkSelectOpen": "",
                "chkSelectJobResume": "0",
                "isHasVideo": "",
                "activeSearch": "1",
                "sortType": "0",
                "requestId": "",
                "timestamp": round(time.time()),
                "pageUrl": "https://ehire.51job.com/Revision/talent/search",
                "fromPageUrl": "https://ehire.51job.com/Revision/talent/search-recommend",
                "webId": "3",
                "userType": "0",
                "jobStatus": '',
                "coType": "",
                "sex": task_info['sex'],
                "jobTerm": "",
                "jpLevel": "",
                "englishLevel": "",
            }
            data = self.set_sign(data, self.accessToken)

            # resumes请求
            resp = self.session.post(url, json.dumps(data), headers=self.headers, verify=False)
            resp_json = resp.json()
            message = resp_json.get("msg")
            status_code = resp_json.get("result")
            log.info(f"message: {message}\nstatus_code: {status_code} {type(status_code)}\n")

            if status_code == "1":  # 成功
                self.status = True
                self.retry_count = 3
                data = resp_json.get("data")
                resume_list = data.get("list")
                total_count = data.get("total")
                segs = data.get("highlight_word")
                if page < 3:
                    SpiderTool.update_position_status(self.db, self._id, self.plt_name, self.crawl_info, job_name, segs, total_count, page)
                if page == 2 and total_count >= 800:
                    self.task_run_tag = False
                log.info(f"resumes请求: job_name:{job_name}\npage:{page}\nsearch_keys:{segs}\ncount:{self.count}\ntotal_count:{total_count}")
                return resume_list, segs
            elif ("重新登录" in message) or ("签名不正确" in message):  # 未获取到登录信息,请您重新登录(Q0002)
                login_tag = self.make_cookies()
                if login_tag == 1:  # 登录成功
                    self.status = True
                    self.retry_count = 1
                    prompt_info = f"{self.plt_name}：账户{self.act_user}重新登录成功，job_name：{job_name}，第{page}页，count:{self.count}  登录成功提示: {message}"
                    log.info(prompt_info)
                    self.wx.send_message(prompt_info)
                elif login_tag == 2:  # 已有用户登录
                    prompt_info = f"{self.plt_name}：账户{self.act_user}已有用户登录，job_name：{job_name}，第{page}页，count:{self.count}  账户信息失效: {login_tag}"
                    log.info(prompt_info)
                    self.wx.send_message(prompt_info)
                    return resume_list, segs
                else:  # 登录失败
                    prompt_info = f"{self.plt_name}：账户{self.act_user}用户登录失败，job_name：{job_name}，第{page}页，count:{self.count}  账户信息失效: {login_tag}，剩余重试次数{self.retry_count}"
                    log.info(prompt_info)
                    self.wx.send_message(prompt_info)
            elif "未找到匹配的求职者" in message:
                self.status = True
                self.task_run_tag = True
                return resume_list, segs
            elif "没有更多数据" in message:
                self.status = True
                return resume_list, segs
            else:  # 其它情况
                SpiderTool.update_account_status(self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                prompt_info = f"{self.plt_name}：账户{self.act_user}获取列表失败，job_name：{job_name}，第{page}页，剩余重试次数{self.retry_count}，message{message}，resp_json: {resp_json}"
                self.wx.send_message(prompt_info)
                return resume_list, segs
        return resume_list, segs

    def next_page_resume(self, job_name, task_info, page):
        while True:
            # 获取列表数据
            resume_list, segs = self.get_resumes(job_name, task_info, page)

            if not self.status: return
            if self.task_run_tag: return
            if not resume_list: return

            # 提取简历列表信息
            self.extract_resume_list(job_name, resume_list, segs, task_info, page)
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
            self.task_run_tag = False

            self.next_page_resume(job_name, task_info, page)
            if not self.status: return
            if self.task_run_tag: continue

    def tasks(self):
        for job_name, task_list in self.task_dict.items():
            position_status, page = SpiderTool.get_position_info(self.db, self.plt_name, self.crawl_info, job_name)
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
            self.pwd = account_info.get("pwd")
            self.login = account_info.get("login")
            self.act_user = account_info.get("user")
            self.act_cookie = account_info.get("cookies")
            self.accessToken = self.act_cookie.get("accessToken")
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
    job51_spider = job51Spider(args)
    job51_spider.run()
