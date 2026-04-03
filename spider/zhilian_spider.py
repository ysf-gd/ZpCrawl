# -*- coding: utf-8 -*-

import setting
import os
import sys
import time
import random
import hashlib
import requests
from requests.exceptions import ConnectionError

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.wechat_msg import WeChat
from utils.extract_utils import ZlExtract
from utils.tool_utils import ToolBox, SpiderTool
from utils.log import log
from db.mongodb import MongoDB

def get_resume_md5(resume_info):
    # 姓名+性别+工作年限+学校+专业+学位+薪资+期望职位+最近职位
    user_name = resume_info.get("userName")
    gender = resume_info.get("gender")
    work_years = resume_info.get("workYears")

    education_experiences = resume_info.get("educationExperiences")
    edu_name = ""
    major_name = ""
    edu_level = ""
    for edu in education_experiences:
        edu_name += edu.get("schoolName")
        major_name += edu.get("majorName")
        edu_level += edu.get("educationLevel")

    salary = resume_info.get("desiredSalary")
    job_type = resume_info.get("desiredJobType")

    work_experiences = resume_info.get("workExperiences")
    company_name = ""
    job_title = ""
    for work in work_experiences:
        company_name += work.get("companyName")
        job_title += work.get("jobSubTitle")

    check_str = f"{user_name}{gender}{work_years}{edu_name}{major_name}{edu_level}{salary}{job_type}{company_name}{job_title}"
    md5hash = hashlib.md5()
    md5hash.update(check_str.encode('utf-8'))
    resume_md5 = md5hash.hexdigest()
    return resume_md5


class ZlSpider:
    def __init__(self, arg, **kwargs):
        self._id = ""
        self.act_user = ""
        self.plt_name = "zhilian"
        self.count = 0
        self.max_count = 0
        self.retry_count = 0
        self.headers = {}
        self.task_dict = {}
        self.act_cookie = {}
        self.account_list = []
        self.task_run_tag = False

        self.wx = WeChat()
        self.system = "linux"  # arg.system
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
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-HK,zh;q=0.9,en;q=0.8",
            "Connection": "keep-alive",
            "Content-Length": "395",
            "Content-Type": "application/json;charset=UTF-8",
            "Host": "rd6.zhaopin.com",
            "Origin": "https://rd6.zhaopin.com",
            "sec-ch-ua": "\"Not_A Brand\";v=\"99\", \"Google Chrome\";v=\"109\", \"Chromium\";v=\"109\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
            "x-zp-action-id": "e16109bfa87d4dce8ebe9e291a698c3c",
            "x-zp-page-code": "4021",
            "y-zp-business-type": "B"
        }

    def init_crawl_info(self):
        crawl_info_list = self.db.find(coll_name=self.crawl_info, limit=1)
        crawl_info_dict = crawl_info_list[0] if crawl_info_list else {}
        self._id = crawl_info_dict.get('_id')
        self.task_dict = crawl_info_dict.get(self.plt_name).get("position")
        self.max_count = crawl_info_dict.get(self.plt_name).get("max_count")
        self.account_list = crawl_info_dict.get(self.plt_name).get("account")

    def check_request(self, resp, tag):
        resp_json = resp.json()
        message = resp_json.get("message")
        status_code = resp_json.get("code")

        if status_code == 200:  # 成功
            if tag == "resumes":
                data = resp_json.get("data")
                resume_list = data.get("list")
                total_count = data.get("foundTotal")
                analyse_words = resume_list[0].get(
                    "analyseWords") if resume_list else ""
            else:
                return True, resp_json
        elif status_code == 401:  # 登录凭证过期
            prompt_info = f"{self.plt_name}：账户{self.act_user}凭证过期，{self.count}"
            self.wx.send_message(prompt_info)
            return False, resp_json
        elif status_code == 100306:  # 今日限额
            prompt_info = f"{self.plt_name}：账户{self.act_user}今日限额，{self.count}"
            self.wx.send_message(prompt_info)
            return False, resp_json

    def get_detail_info(self, resume_k, resume_number, resume_t, resume_lang, keywords):
        condition_dict = {
            "keyword": keywords,
            "analyseWords": [{"rawWord": keywords, "type": "KEYWORD", "words": []}]
        }
        data = {
            "condition": condition_dict,
            "isOperator": "rd",
            "k": resume_k,
            "resumeLanguage": str(resume_lang),
            "resumeNumber": resume_number,
            "skipRead": False,
            "sourceId": 'null',
            "sourceType": None,
            "t": resume_t
        }
        url = f"https://rd6.zhaopin.com/api/resume/detail?_={int(time.time()*1000)}&x-zp-page-request-id=61a382b5deea453cafbdbd2d77534e87-1686813119819-3659&x-zp-client-id=2ededebe-48b5-4490-b7c7-f0e6adcccf8e"
        self.headers[
            'Referer'] = f"https://rd6.zhaopin.com/app/search?resumeNumber={resume_number}"

        resp = requests.post(url=url, json=data,
                             headers=self.headers, cookies=self.act_cookie)
        self.count += 1
        SpiderTool.update_count(
            self.db, self.plt_name, self.crawl_info, self.act_user, self.count, self._id)

        resp_json = resp.json()
        message = resp_json.get("message")
        status_code = resp_json.get("code")

        if status_code == 100306:  # 今日限额
            self.status = False
            SpiderTool.update_account_status(
                self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
            prompt_info = f"{self.plt_name}：账户{self.act_user}今日限额"
            self.wx.send_message(prompt_info)
            return False, resp_json
        return True, resp_json

    def extract_resume_list(self, job_name, resume_list, segs, value_list, page):
        for resume_ in resume_list:
            resume_k = resume_.get("resumeK")
            resume_id = resume_.get("resumeNumber")
            resume_t = resume_.get("resumeT")
            resume_lang = resume_.get("resumeLanguage")

            # 判断新增简历是否为已有简历
            geek_md5 = get_resume_md5(resume_)
            check_count = SpiderTool.check_id(
                self.resume_info, self.db, resume_id, geek_md5)
            if check_count == 1:
                continue

            # 获取简历详情数据
            detail_status, info = self.get_detail_info(
                resume_k, resume_id, resume_t, resume_lang, value_list[0])
            if not detail_status:
                return

            file_name = SpiderTool.save_to_file(
                job_name, info, self.file_path, self.file_tag)
            data_info = ZlExtract.extract_info(
                info, resume_id, file_name, job_name)
            data_info["geek_md5"] = geek_md5
            SpiderTool.save_to_db(data_info, self.resume_info, self.db)

            if not self.status:
                return
            time.sleep(random.randint(20, 40))
        SpiderTool.update_position_status(
            self.db, self._id, self.plt_name, self.crawl_info, job_name, segs=None, total_count=None, page=page)

    def get_resumes(self, job_name, task_info, page):
        resume_list = []
        segs = ""
        task_info["pageNo"] = page if page > 1 else 1
        url = f"https://rd6.zhaopin.com/api/talent/search/list?_={int(time.time()*1000)}&x-zp-page-request-id=bf70811c44c04e93b7d77780a6e02def-1686732071156-957451&x-zp-client-id=2ededebe-48b5-4490-b7c7-f0e6adcccf8e"
        self.status = False

        while self.retry_count >= 1:
            self.retry_count -= 1
            try:
                # resumes请求
                resp = requests.post(
                    url=url, json=task_info, headers=self.headers, cookies=self.act_cookie)
                resp_json = resp.json()
                status_code = resp_json.get("code")

                log.info(
                    f"resumes请求: job_name:{job_name}\npage:{page}\nstatus_code:{status_code}\ncount:{self.count}")
                if status_code == 200:  # 成功
                    self.retry_count = 3
                    self.status = True
                    data = resp_json.get("data")
                    total_count = data.get("foundTotal")
                    resume_list = data.get("list")
                    if resume_list:
                        segs = resume_list[0].get("analyseWords")
                    if page < 3:
                        SpiderTool.update_position_status(
                            self.db, self._id, self.plt_name, self.crawl_info, job_name, segs, total_count, page)
                    if page == 2 and total_count >= 800:
                        self.task_run_tag = False
                    log.info(f"resume请求: total count: {total_count}")
                    return resume_list, segs
                elif status_code == 401:  # 凭证过期
                    SpiderTool.update_account_status(
                        self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                    prompt_info = f"{self.plt_name}：账户{self.act_user}获取列表失败，job_name：{job_name}，第{page}页"
                    self.wx.send_message(prompt_info)
                    return resume_list, segs
                else:
                    return resume_list, segs
            except ConnectionError as ce:
                log.info(f"Connection Error: {ce}")
            except Exception as e:
                log.info(f"Exception: {e}")
            finally:
                ToolBox.random_sleep(10)
        return resume_list, segs

    def next_page_resume(self, job_name, task_info, page):
        value_list = task_info.get("conditions")[0].get("values")
        while True:
            # 获取列表数据
            resume_list, segs = self.get_resumes(job_name, task_info, page)
            if not self.status:
                return
            if self.task_run_tag:
                return
            if not resume_list:
                return

            # 提取简历列表信息
            self.extract_resume_list(
                job_name, resume_list, segs, value_list, page)
            if not self.status:
                return
            if self.task_run_tag:
                return

            if self.count >= self.max_count:
                SpiderTool.update_account_status(
                    self.db, self.plt_name, self.crawl_info, self.act_user, False, self._id)
                self.status = False
                prompt_info = f"{self.plt_name}：账户{self.act_user}超过最大数量，{self.count}"
                log.info(prompt_info)
                self.wx.send_message(prompt_info)

            if not self.status:
                return

            if page >= 7:
                return
            page += 1

    def request_task(self, job_name, task_list, page):
        for task_info in task_list:
            self.task_run_tag = False

            self.next_page_resume(job_name, task_info, page)
            if not self.status:
                return
            if self.task_run_tag:
                continue

    def tasks(self):
        for job_name, task_list in self.task_dict.items():
            position_status, page = SpiderTool.get_position_info(
                self.db, self.plt_name, self.crawl_info, job_name)
            if position_status:
                continue

            count_ = self.count
            self.request_task(job_name, task_list, page)
            self.dict_info[job_name] = self.count - count_

            if not self.status:
                return
            if self.task_run_tag:
                continue

            SpiderTool.update_position_status(
                self.db, self._id, self.plt_name, self.crawl_info, job_name)
            log.info(
                f"{job_name}抓取完成! {self.count} {self.status} {self.task_run_tag}")

    def run(self):
        self.wx.send_message(f"{self.plt_name}：抓取开始")
        for account_info in self.account_list:
            self.dict_info = {}
            self.count = account_info.get('count')
            self.retry_count = account_info.get('retry_count')
            self.act_user = account_info.get("user")
            self.act_cookie = account_info.get("cookies")
            self.status = account_info.get("status")
            log.info(
                f"\nuser:{self.act_user}\nstatus:{self.status}\ncount:{self.count}")

            if not self.act_user:
                continue
            if not self.status:
                continue
            if self.count >= self.max_count:
                continue

            self.tasks()
            self.wx.send_message(
                f"{self.plt_name}：账户{self.act_user}抓取完成，账户状态{self.status}，当日累计抓取{self.count}，抓取信息：{self.dict_info}")
        self.wx.send_message(f"{self.plt_name}：抓取完成")


if __name__ == "__main__":
    args = ToolBox.init_arg_parse()
    zl_spider = ZlSpider(args)
    zl_spider.run()
