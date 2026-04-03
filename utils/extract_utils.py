from datetime import datetime
import random
import hashlib
import time
import json
import re
import sys
import os


sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import setting
from utils.log import log
from utils.tool_utils import CrawlException

class Updata_db:
    def __init__(self):
        pass

    # 更改工作年限
    @staticmethod
    def update_work_year(field_):
        work_year = 0
        if not field_:
            pass
        elif isinstance(field_, int):
            work_year = field_
        elif "应届生" in field_:
            pass
        elif "无经验" in field_ or "无工作经验" in field_:
            pass
        elif "年" in field_:
            result_ = re.findall(r"\d+", field_)
            if result_:
                result_ = result_[0]
            work_year = result_
        else:
            try:
                work_year = float(field_)
            except ValueError:
                print('')
        return work_year

    @staticmethod
    def process_unit(pre_str):
        # print(pre_str)
        result = re.findall(r"(\d+\.?\d*)", pre_str)
        result = result[0] if result else result
        if "万" in pre_str:
            result = int(float(result) * 10000)
        if "千" in pre_str:
            result = int(result) * 1000
        else:
            result = int(result)
        return result

    @staticmethod
    def job_intent_k(pre_str):
        salary_text = pre_str
        result = re.findall(r"(\d+)?[-|]?(\d+)?[k|K][×|]?(\d+)?", pre_str)
        result = result[0] if result else result
        if len(result) == 3:
            result_0 = result[0]
            result_1 = result[1]
            result_2 = result[2]
            if result_0 and result_1 and result_2:
                salary_min = int(result_0) * 1000
                salary_max = int(result_1) * 1000
                salary_count = result_2
                salary_text = f"{salary_min}-{salary_max}x{salary_count}"
            elif result_0 and result_1:
                salary_min = int(result_0) * 1000
                salary_max = int(result_1) * 1000
                salary_text = f"{salary_min}-{salary_max}"
            elif result_0 and result_2:
                salary_max = int(result_0) * 1000
                salary_count = result_2
                salary_text = f"{salary_max}x{salary_count}"
            else:
                print(result)
        else:
            print(result)
        return salary_text

    # 更改期望薪资
    @staticmethod
    def update_job_intent_salary(expect_salary):
        cache_list = []
        if not expect_salary:
            pass
        salary_text = expect_salary
        expect_salary = expect_salary.replace("Months", "薪").replace("Month", "薪").replace("RMB/day","元/天").replace("元/月","").replace("/月", "").replace("~", "-").replace(" ", "")
        if "年" in expect_salary:
            expect_salary = expect_salary.replace("/年", "").split("-")
            if len(expect_salary) == 1:
                salary_text = Updata_db.process_unit(expect_salary[0])
                salary_text = int(salary_text / 12)
            elif len(expect_salary) == 2:
                salary_min = Updata_db.process_unit(expect_salary[0])
                salary_max = Updata_db.process_unit(expect_salary[1])
                salary_min = int(salary_min / 12)
                salary_max = int(salary_max / 12)
                salary_text = f"{salary_min}-{salary_max}"
        elif "k" in expect_salary or "K" in expect_salary:
            salary_text = Updata_db.job_intent_k(expect_salary)
        elif "千" in expect_salary and "万" in expect_salary:
            result = re.findall(r"(\d+).*?(\d+\.?\d*)", expect_salary)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(result[0]) * 1000
                salary_max = int(float(result[1]) * 10000)
                salary_text = f"{salary_min}-{salary_max}"
            else:
                print(f"{expect_salary}  {result}")
        elif expect_salary.count("千") == 2:
            result = re.findall(r"(\d+).*?(\d+\.?\d*)", expect_salary)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(result[0]) * 1000
                salary_max = int(result[1]) * 1000
                salary_text = f"{salary_min}-{salary_max}"
            else:
                print(f"{expect_salary}  {result}")
        elif expect_salary.count("万") == 2:
            result = re.findall(r"(\d+\.?\d*).*?(\d+\.?\d*)", expect_salary)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(float(result[0]) * 10000)
                salary_max = int(float(result[1]) * 10000)
                salary_text = f"{salary_min}-{salary_max}"
            else:
                print(f"{expect_salary}  {result}")
        elif "元/天" in expect_salary:
            result = re.findall(r"(\d+).*?(\d+\.?\d*)", expect_salary)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(result[0]) * 30
                salary_max = int(result[1]) * 30
                salary_text = f"{salary_min}-{salary_max}"
            else:
                print(f"{expect_salary}  {result}")
        elif "面议" in expect_salary:
            salary_text = ""
        elif "以上" in expect_salary or "以下" in expect_salary:
            result = re.findall(r"(\d+)", expect_salary)
            result = result[0] if result else result
            if "千" in expect_salary:
                salary_text = f"{int(result) * 1000}"
            elif "万" in expect_salary:
                salary_text = f"{int(result) * 10000}"
            else:
                salary_text = f"{int(result)}"
        else:
            result = expect_salary.split("-")
            if len(result) == 2:
                if result[0].isdigit() and result[1].isdigit():
                    salary_text = f"{result[0]}-{result[1]}"
            elif len(result) == 1:
                if result[0].isdigit():
                    salary_text = f"{result[0]}"
            else:
                if expect_salary not in cache_list:
                    cache_list.append(expect_salary)
        return salary_text

    @staticmethod
    def re_birthday(pre_str):
        re_result = re.findall(r"\((.*?)年(.*?)月\)", pre_str)
        if re_result:
            re_result = re_result[0]
        birthday_str = "-".join(re_result)
        return birthday_str

    @staticmethod
    def re_age(pre_str):
        try:
            if pre_str is None:
                re_result = None
            elif isinstance(pre_str, int) and not isinstance(pre_str, bool):
                re_result = pre_str
                # print(f"{pre_str}      {pre_str}")
            elif pre_str.isdigit():
                re_result = int(pre_str)
                # print(f"{pre_str}      {re_result}")
            else:
                re_result = re.findall(r"(.*?)[岁| |y|Y|]", pre_str)
                if re_result:
                    re_result = re_result[0]
                # print(f"{pre_str}      {re_result[0]}")
            return re_result
        except Exception as e:
            exc_type = type(e).__name__
            exc_msg = str(e)
            print(f"发生异常：{pre_str}   {exc_type} - {exc_msg}")
            import traceback
            traceback.print_exc()

    # 更改年龄
    @staticmethod
    def update_age(field_):
        age = Updata_db.re_age(field_)
        return age


class BossExtract:
    @staticmethod
    def extract_base_info(geek_detail, dict_info):
        geek_base_info = geek_detail.get("geekBaseInfo")
        dict_info["name"] = geek_base_info.get("name")
        age = geek_base_info.get("age")
        dict_info["age"] = age
        gender_code = geek_base_info.get("gender")
        dict_info["gender"] = "男" if gender_code == 1 else "女"
        dict_info["work_status"] = geek_base_info.get("applyStatusContent")
        dict_info["work_year"] = geek_base_info.get("workYears")
        dict_info["degree"] = geek_base_info.get("degreeCategory")
        dict_info["birthday"] = time.localtime().tm_year - age
        dict_info["introduce"] = geek_base_info.get("userDescription")

    @staticmethod
    def extract_edu_info(geek_detail, dict_info):
        edu_exp_list = geek_detail.get("geekEduExpList")
        edu_list = []
        for edu_exp in edu_exp_list:
            edu_info = {}
            if not dict_info.get("college"):
                dict_info["college"] = edu_exp.get("school")
            if not dict_info.get("grad_time"):
                dict_info["grad_time"] = edu_exp.get("endYearStr")
            if not dict_info.get("major"):
                dict_info["major"] = edu_exp.get("major")

            edu_info["edu_college"] = edu_exp.get("school")
            edu_info["start_date"] = edu_exp.get("startYearStr")
            edu_info["end_date"] = edu_exp.get("endYearStr")
            edu_info["edu_degree"] = edu_exp.get("degreeName")
            edu_info["edu_major"] = edu_exp.get("major")

            edu_info['edu_college_type'] = None  # 调接口返回
            edu_info['edu_college_rank'] = None
            edu_list.append(edu_info)

        dict_info['education_objs'] = edu_list

    @staticmethod
    def extract_expect_info(geek_detail, dict_info):
        geek_expect_list = geek_detail.get("geekExpectList")
        expect_list = []
        for expect in geek_expect_list:
            expect_info = {}
            expect_info["expect_job"] = expect.get("positionCategory")
            lowSalary = expect.get("lowSalary")
            highSalary = expect.get("highSalary")
            if lowSalary:
                expect_info["expect_salary_min"] = lowSalary
            if highSalary:
                expect_info["expect_salary_max"] = highSalary
            expect_info["expect_salary"] = f"{lowSalary*1000}-{highSalary*1000}" if highSalary else lowSalary
            expect_info["expect_jlocation"] = expect.get("locationName")
            expect_info["expect_jindustry"] = expect.get("industryDesc")
            expect_list.append(expect_info)
        dict_info['job_intent'] = expect_list

    @staticmethod
    def extract_work_info(geek_detail, dict_info):
        geek_work_exp_list = geek_detail.get("geekWorkExpList")
        work_list = []
        for work in geek_work_exp_list:
            expect_info = {}
            expect_info["job_cpy"] = work.get("company")
            expect_info["job_industry"] = work.get("industry")

            position_name = work.get("positionName")
            if ">" in position_name and "<" in position_name:
                position_repl = re.findall(r">(.*?)<", position_name)
                expect_info["job_position"] = "".join(position_repl)
            else:
                expect_info["job_position"] = position_name
            responsibility = work.get("responsibility")

            if ">" in responsibility and "<" in responsibility:
                responsibility = re.findall(r">(.*?)<", responsibility)
                # print(f"{responsibility=}")
                expect_info["job_content"] = "".join(responsibility)
            else:
                expect_info["job_content"] = responsibility

            expect_info["job_dept"] = work.get("department")

            expect_info["start_date"] = work.get("startYearMonStr")
            end_date_pre = work.get("endYearMonStr")
            if "至今" in end_date_pre:
                end_date = time.strftime('%Y.%m', time.localtime())
            else:
                end_date = end_date_pre
            expect_info["end_date"] = end_date

            dict_info['work_start_time'] = work.get("startYearMonStr")
            if not dict_info.get("work_position"):
                dict_info['work_position'] = expect_info["job_position"]
            if not dict_info.get("work_company"):
                dict_info['work_company'] = expect_info["job_cpy"]
            if not dict_info.get("work_industry"):
                dict_info['work_industry'] = expect_info["job_industry"]

            work_list.append(expect_info)
        dict_info['job_exp_objs'] = work_list

    @staticmethod
    def extract_proj_info(geek_detail, dict_info):
        geek_proj_exp_list = geek_detail.get("geekProjExpList")
        proj_list = []
        for proj in geek_proj_exp_list:
            proj_info = {}
            proj_info["proj_name"] = proj.get("name")
            proj_info["proj_position"] = proj.get("roleName")
            description = proj.get("description")

            if ">" in description and "<" in description:
                description = re.findall(r">(.*?)<", description)
                # print(f"{description=}")
                proj_info["proj_content"] = "".join(description)
            else:
                proj_info["proj_content"] = description

            proj_info["proj_resp"] = proj.get("performance")
            proj_info["start_date"] = proj.get("startYearMonStr")
            end_date_pre = proj.get("endYearMonStr")
            if "至今" in end_date_pre:
                end_date = time.strftime('%Y.%m', time.localtime())
            else:
                end_date = end_date_pre
            proj_info["end_date"] = end_date
            proj_list.append(proj_info)
        dict_info['proj_exp_objs'] = proj_list

    @staticmethod
    def extract_info(info, resume_id, file_name, job_name):
        dict_info = {}
        str_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S:%f")
        _id = str_now.replace("-", "").replace(" ", "").replace(":", "")[:17] + str(random.randint(100, 999))
        md5hash = hashlib.md5()

        dict_info['_id'] = _id
        dict_info['crt_time'] = datetime.utcnow()
        dict_info['resume_source'] = "BOSS直聘"
        dict_info['resume_import'] = '自动'
        dict_info['resume_name'] = file_name
        dict_info['job_name'] = job_name
        dict_info['crt_personnel'] = 'zjx'
        dict_info['skills_objs'] = []

        zp_data = info.get("zpData")
        if not zp_data:
            log.info(f"not zp_data: {file_name}")
            return dict_info

        resume_id = zp_data.get("encryptGeekId")
        log.info(f"resume_id: {resume_id}")
        md5hash.update(resume_id.encode('utf-8'))
        md5 = md5hash.hexdigest()
        dict_info['md5'] = md5
        dict_info['resume_id'] = resume_id

        geek_detail = zp_data.get("geekDetail")
        if not geek_detail:
            return dict_info
        BossExtract.extract_base_info(geek_detail, dict_info)
        BossExtract.extract_edu_info(geek_detail, dict_info)
        BossExtract.extract_expect_info(geek_detail, dict_info)
        BossExtract.extract_work_info(geek_detail, dict_info)
        BossExtract.extract_proj_info(geek_detail, dict_info)
        """
            for k, v in dict_info.items():
                if type(v) == list:
                    print(f"k: {k}")
                    for _ in v:
                        print(_)
                else:
                    print(k, v, type(v))
        """

        resp_json = CrawlException.convert_obj_to_str(dict_info)
        edu_tags, job_tags, proj_tags = CrawlException.get_resume_tags_info(resp_json, "test")
        dict_info['edu_tags'] = edu_tags
        dict_info['job_tags'] = job_tags
        dict_info['proj_tags'] = proj_tags
        
        return dict_info


class ZlExtract:
    @staticmethod
    def process_unit(pre_str):
        result = re.findall(r"(\d+\.?\d*)", pre_str)
        result = result[0] if result else result
        if "万" in pre_str:
            result = int(float(result) * 10000)
        if "千" in pre_str:
            result = int(result) * 1000
        else:
            result = int(result)
        return result

    @staticmethod
    def job_intent_k(pre_str):
        salary_min = None
        salary_max = None
        result = re.findall(r"(\d+)?[k|K]?[-|]?(\d+)?[k|K][×|]?(\d+)?", pre_str)
        result = result[0] if result else result
        if len(result) == 3:
            result_0 = result[0]
            result_1 = result[1]
            result_2 = result[2]
            if result_0 and result_1 and result_2:
                salary_min = int(result_0) * 1000
                salary_max = int(result_1) * 1000
            elif result_0 and result_1:
                salary_min = int(result_0) * 1000
                salary_max = int(result_1) * 1000
            elif result_0 and result_2:
                salary_max = int(result_0) * 1000
        return salary_min, salary_max

    @staticmethod
    def extract_salary(salary_str):
        salary_str = salary_str.replace("Months", "薪").replace("Month", "薪").replace("RMB/day", "元/天").replace(
            "元/月", "").replace("/月", "").replace("~", "-").replace(" ", "")
        salary_min = None
        salary_max = None
        if "年" in salary_str:
            salary_str = salary_str.replace("/年", "").split("-")
            if len(salary_str) == 1:
                salary_text = ZlExtract.process_unit(salary_str[0])
                salary_text = int(salary_text / 12)
            elif len(salary_str) == 2:
                salary_min = ZlExtract.process_unit(salary_str[0])
                salary_max = ZlExtract.process_unit(salary_str[1])
                salary_min = int(salary_min / 12)
                salary_max = int(salary_max / 12)
        elif "k" in salary_str or "K" in salary_str:
            salary_min, salary_max = ZlExtract.job_intent_k(salary_str)
        elif "千" in salary_str and "万" in salary_str:
            result = re.findall(r"(\d+).*?(\d+\.?\d*)", salary_str)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(result[0]) * 1000
                salary_max = int(float(result[1]) * 10000)
        elif salary_str.count("千") == 2:
            result = re.findall(r"(\d+).*?(\d+\.?\d*)", salary_str)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(result[0]) * 1000
                salary_max = int(result[1]) * 1000
        elif salary_str.count("万") == 2:
            result = re.findall(r"(\d+\.?\d*).*?(\d+\.?\d*)", salary_str)
            result = result[0] if result else result
            if len(result) == 2:
                salary_min = int(float(result[0]) * 10000)
                salary_max = int(float(result[1]) * 10000)
        return salary_min, salary_max

    @staticmethod
    def extract_base_info(user_info, dict_info):
        dict_info["name"] = user_info.get("name")
        dict_info["age"] = user_info.get("age")
        dict_info["gender"] = user_info.get("genderLabel")
        dict_info["work_status"] = user_info.get("careerStateLabel")

        dict_info["work_year"] = user_info.get("workYears")
        dict_info["degree"] = user_info.get("maxEducationLabel")
        dict_info["birthday"] = f'{user_info.get("birthYear")}-{user_info.get("birthMonth")}'
        dict_info['hometown_address'] = user_info.get("huKouLabel")
        dict_info["work_start_time"] = f'{user_info.get("yearStartWorking")}-{user_info.get("monthStartWorking")}'
        city_label = user_info.get("cityLabel")
        if city_label.find(" "):
            dict_info['living_address'] = city_label[:city_label.find(" ")].replace("现居", "")
        else:
            dict_info['living_address'] = city_label.replace("现居", "")
        dict_info['polit_status'] = user_info.get("politicsBackgroundLabel")

    @staticmethod
    def extract_lang_info(resume_info, dict_info):
        lang_exp_list = resume_info.get("languageSkills")
        lang_list = []
        for lang in lang_exp_list:
            lang_info = {}
            lang_info["language_name"] = lang.get("name")
            lang_info["language_read_write"] = lang.get("readWriteSkill")
            lang_info["language_listen_speak"] = lang.get("hearSpeakSkill")

            lang_list.append(lang_info)
        dict_info['lang_objs'] = lang_list

    @staticmethod
    def extract_skill_info(resume_info, dict_info):
        skill_exp_list = resume_info.get("languageSkills")
        slill_list = []
        for lang in skill_exp_list:
            slill_info = {}
            slill_info["skills_name"] = lang.get("name")
            slill_info["skills_level"] = lang.get("mastery")
            slill_info["skills_time"] = lang.get("usedMonths")

            slill_list.append(slill_info)
        dict_info['skills_objs'] = slill_list

    @staticmethod
    def extract_edu_info(resume_info, dict_info):
        edu_exp_list = resume_info.get("educationExperiences")
        edu_list = []
        for edu_exp in edu_exp_list:
            edu_info = {}
            edu_info["edu_college"] = edu_exp.get("schoolName")

            begin_time = edu_exp.get("beginTime")
            edu_info["start_date"] = datetime.fromtimestamp(begin_time / 1000).strftime("%Y-%m")

            end_time = edu_exp.get("endTime")
            edu_info["end_date"] = datetime.fromtimestamp(end_time / 1000).strftime("%Y-%m")

            edu_info["edu_degree"] = edu_exp.get("educationLabel")
            edu_info["edu_major"] = edu_exp.get("major")
            edu_info["edu_recruit"] = edu_exp.get("educationFullTimeLabel")

            edu_info['edu_college_type'] = None  # 调接口返回
            edu_info['edu_college_rank'] = None
            edu_list.append(edu_info)

            if not dict_info.get("college"):
                dict_info["college"] = edu_exp.get("schoolName")
            if not dict_info.get("grad_time"):
                dict_info["grad_time"] = edu_info["end_date"]
            if not dict_info.get("major"):
                dict_info["major"] = edu_info["edu_major"]
            if not dict_info.get("recruit"):
                dict_info["recruit"] = edu_info["edu_recruit"]

        dict_info['education_objs'] = edu_list

    @staticmethod
    def extract_expect_info(resume_info, dict_info):
        purposes_list = resume_info.get("purposes")
        expect_list = []
        for purposes in purposes_list:
            expect_info = {}
            expect_info["expect_job"] = purposes.get("jobTypeLabel")
            # TODO 期望薪资修改
            salary_label = purposes.get("salaryLabel")  # '9千-1万/月'
            expect_info["expect_salary"] = salary_label
            expect_salary_min, expect_salary_max = ZlExtract.extract_salary(salary_label)
            if expect_salary_min:
                expect_info["expect_salary_min"] = expect_salary_min
            if expect_salary_max:
                expect_info["expect_salary_max"] = expect_salary_max
            expect_info["expect_jlocation"] = purposes.get("location")
            expect_info["expect_jindustry"] = purposes.get("industryLabel")
            expect_list.append(expect_info)
        dict_info['job_intent'] = expect_list

    @staticmethod
    def extract_work_info(resume_info, dict_info):
        geek_work_exp_list = resume_info.get("workExperiences")
        work_list = []
        for work in geek_work_exp_list:
            expect_info = {}
            expect_info["job_cpy"] = work.get("orgName")
            expect_info["job_position"] = f'{work.get("jobTitle")} {work.get("jobSubTitle")}'
            expect_info["job_content"] = work.get("description")
            expect_info["job_dept"] = work.get("department")

            begin_time = work.get("beginTime")
            expect_info["start_date"] = datetime.fromtimestamp(begin_time / 1000).strftime("%Y-%m")
            end_time = work.get("endTime")
            if end_time:
                expect_info["end_date"] = datetime.fromtimestamp(end_time / 1000).strftime("%Y-%m")
            else:
                expect_info["end_date"] = time.strftime('%Y.%m', time.localtime())

            # TODO 工作薪资需要修改
            job_salary = work.get("salaryLabel")  # '8K-10K/月'
            expect_info["job_salary"] = job_salary

            job_salary_min, job_salary_max = ZlExtract.extract_salary(job_salary)
            if job_salary_min:
                expect_info["job_salary_min"] = job_salary_min
            if job_salary_max:
                expect_info["job_salary_max"] = job_salary_max

            work_list.append(expect_info)

            if not dict_info.get("work_position"):
                dict_info['work_position'] = expect_info["job_position"]
            if not dict_info.get("work_company"):
                dict_info['work_company'] = expect_info["job_cpy"]
            # TODO 当前薪资增加上限下限
            if not dict_info.get("work_salary"):
                work_salary = expect_info["job_salary"]
                dict_info['work_salary'] = work_salary

                work_salary_min, work_salary_max = ZlExtract.extract_salary(job_salary)
                if work_salary_min:
                    dict_info["work_salary_min"] = work_salary_min
                if work_salary_max:
                    dict_info["work_salary_max"] = work_salary_max

        dict_info['job_exp_objs'] = work_list

    @staticmethod
    def extract_proj_info(resume_info, dict_info):
        geek_proj_exp_list = resume_info.get("projectExperiences")
        proj_list = []
        for proj in geek_proj_exp_list:
            proj_info = {}
            proj_info["proj_name"] = proj.get("name")
            proj_info["proj_content"] = proj.get("description")

            proj_info["proj_resp"] = proj.get("responsibility")
            begin_time = proj.get("beginTime")
            proj_info["start_date"] = datetime.fromtimestamp(begin_time / 1000).strftime("%Y-%m")
            end_time = proj.get("endTime")
            if end_time:
                proj_info["end_date"] = datetime.fromtimestamp(end_time / 1000).strftime("%Y-%m")
            else:
                proj_info["end_date"] = time.strftime('%Y.%m', time.localtime())
            proj_list.append(proj_info)
        dict_info['proj_exp_objs'] = proj_list

    @staticmethod
    def extract_info(info, resume_id, file_name, job_name):
        dict_info = {}
        str_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S:%f")
        _id = str_now.replace("-", "").replace(" ", "").replace(":", "")[:17] + str(random.randint(100, 999))
        md5hash = hashlib.md5()
        md5hash.update(resume_id.encode('utf-8'))
        md5 = md5hash.hexdigest()

        if resume_id:
            dict_info["resume_url"] = f"https://rd6.zhaopin.com/app/search?resumeNumber={resume_id}"
        dict_info['_id'] = _id
        dict_info['crt_time'] = datetime.utcnow()
        dict_info['resume_source'] = "智联"
        dict_info['resume_import'] = '自动'
        dict_info['resume_name'] = file_name
        dict_info['job_name'] = job_name
        dict_info['crt_personnel'] = 'zjx'
        dict_info['resume_id'] = resume_id
        dict_info['md5'] = md5
        dict_info['skills_objs'] = []

        data = info.get("data")
        user_info = data.get("user")
        resume_info = data.get("resume")
        dict_info["introduce"] = resume_info.get("selfEvaluation")
        ZlExtract.extract_base_info(user_info, dict_info)
        ZlExtract.extract_lang_info(resume_info, dict_info)
        ZlExtract.extract_skill_info(resume_info, dict_info)
        ZlExtract.extract_edu_info(resume_info, dict_info)
        ZlExtract.extract_expect_info(resume_info, dict_info)
        ZlExtract.extract_work_info(resume_info, dict_info)
        ZlExtract.extract_proj_info(resume_info, dict_info)
        """
        for k, v in dict_info.items():
            if type(v) == list:
                print(f"k: {k}")
                for _ in v:
                    print(_)
            else:
                print(k, v, type(v))
        """
        

        resp_json = CrawlException.convert_obj_to_str(dict_info)
        edu_tags, job_tags, proj_tags = CrawlException.get_resume_tags_info(resp_json, "test")
        dict_info['edu_tags'] = edu_tags
        dict_info['job_tags'] = job_tags
        dict_info['proj_tags'] = proj_tags
        
        return dict_info


class LpExtract:
    @staticmethod
    def extract_base_info(user_info, dict_info):
        age = user_info.get("birthYearAge")
        dict_info["age"] = age
        dict_info["birthday"] = time.localtime().tm_year - int(age)  # 出生时间
        dict_info["gender"] = user_info.get("sex")
        dict_info["work_status"] = user_info.get("resHopeName")

        dict_info["work_year"] = user_info.get("workStartYearAge")
        dict_info["degree"] = user_info.get("eduLevelName")
        dict_info["birthday"] = f'{user_info.get("birthYear")}-{user_info.get("birthMonth")}'

        dict_info["city"] = user_info.get("dqName")
        dict_info["work_location"] = user_info.get("dqName")
        dict_info["work_position"] = user_info.get("resTitle")
        dict_info["work_company"] = user_info.get("resCompany")

    @staticmethod
    def extract_lang_info(lang_info_list, dict_info):
        lang_list = []
        for lang in lang_info_list:
            lang_info = {}
            lang_info["language_name"] = lang.get("languageTypeName")
            lang_list.append(lang_info)
        dict_info['lang_objs'] = lang_list

    @staticmethod
    def extract_skill_info(skill_info_list, dict_info):
        slill_list = []
        for skill in skill_info_list:
            if isinstance(skill, str):
                slill_info = {}
                slill_info["skills_name"] = skill
                slill_info["skills_level"] = ""

                slill_list.append(slill_info)
            else:
                assert False, f"lpExtract error: skill 不为字符串，{type(skill)}  {skill}"
        dict_info['skills_objs'] = slill_list

    @staticmethod
    def extract_edu_info(edu_exp_list, dict_info):
        edu_list = []
        for edu_exp in edu_exp_list:
            edu_info = {}
            edu_info["edu_college"] = edu_exp.get("redSchool")

            edu_info["start_date"] = f'{edu_exp.get("startYear")}-{edu_exp.get("startMonth")}'
            edu_info["end_date"] = f'{edu_exp.get("endYear")}-{edu_exp.get("endMonth")}'

            edu_info["edu_degree"] = edu_exp.get("redDegreeName")
            edu_info["edu_major"] = edu_exp.get("redSpecial")

            edu_info['edu_college_type'] = None  # 调接口返回
            edu_info['edu_college_rank'] = None
            edu_list.append(edu_info)

            if not dict_info.get("grad_time"):
                dict_info["grad_time"] = edu_info["end_date"]
            if not dict_info.get("college"):
                dict_info["college"] = edu_info["edu_college"]
            if not dict_info.get("major"):
                dict_info["major"] = edu_info["edu_major"]
        dict_info['education_objs'] = edu_list

    @staticmethod
    def extract_expect_info(expect_info_list, dict_info):
        expect_list = []
        for purposes in expect_info_list:
            expect_info = {}
            expect_info["expect_job"] = purposes.get("wantJobtitleName")
            salary_lower = purposes.get("wantSalaryLower")
            salary_upper = purposes.get("wantSalaryUpper")
            salary_months = purposes.get("wantSalMonths")
            expect_info["expect_salary"] = f"{salary_lower}-{salary_upper}x{salary_months}"
            expect_info["expect_salary_min"] = salary_lower
            expect_info["expect_salary_max"] = salary_upper
            expect_info["expect_jlocation"] = purposes.get("wantDqName")
            expect_info["expect_jindustry"] = purposes.get("wantIndustryName")
            expect_list.append(expect_info)
        dict_info['job_intent'] = expect_list

    @staticmethod
    def extract_work_info(work_info, dict_info):
        geek_work_exp_list = work_info.get("data")
        work_list = []
        work_exp_length = len(geek_work_exp_list)
        for work in geek_work_exp_list:
            expect_info = {}
            expect_info["job_cpy"] = work.get("rwCompname")
            expect_info["job_position"] = work.get("rwTitle")
            expect_info["job_content"] = work.get("rwDuty")
            rw_salary = work.get("rwSalary")

            expect_info["job_salary"] = rw_salary
            expect_info["job_salary_min"] = rw_salary
            expect_info["job_industry"] = work.get("rwIndustryName")

            expect_info["start_date"] = f'{work.get("startYear")}-{work.get("startMonth")}'
            expect_info["end_date"] = f'{work.get("endYear")}-{work.get("endMonth")}'
            work_list.append(expect_info)

            if not dict_info.get("work_industry"):
                dict_info["work_industry"] = work.get("rwIndustryName")
            if geek_work_exp_list.index(work) == (work_exp_length - 1):
                dict_info["work_start_time"] = expect_info["start_date"]
        dict_info['job_exp_objs'] = work_list

    @staticmethod
    def extract_proj_info(geek_proj_exp_list, dict_info):
        proj_list = []
        for proj in geek_proj_exp_list:
            proj_info = {}
            proj_info["proj_cpy"] = proj.get("rpdCompname")
            proj_info["proj_name"] = proj.get("rpdName")
            proj_info["proj_content"] = proj.get("rpdDuty")
            proj_info["proj_resp"] = proj.get("rpdAchievement")

            proj_info["start_date"] = f'{proj.get("startYear")}-{proj.get("startMonth")}'
            proj_info["end_date"] = f'{proj.get("endYear")}-{proj.get("endMonth")}'
            proj_list.append(proj_info)
        dict_info['proj_exp_objs'] = proj_list

    @staticmethod
    def extract_info(info, work_info, resume_id, file_name, job_name):
        dict_info = {}
        str_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S:%f")
        _id = str_now.replace("-", "").replace(" ", "").replace(":", "")[:17] + str(random.randint(100, 999))
        md5hash = hashlib.md5()
        md5hash.update(resume_id.encode('utf-8'))
        md5 = md5hash.hexdigest()

        if resume_id:
            dict_info["resume_url"] = f"https://h.liepin.com/resume/showresumedetail/?res_id_encode={resume_id}"
        dict_info['_id'] = _id
        dict_info['crt_time'] = datetime.utcnow()
        dict_info['resume_source'] = "猎聘猎头端"
        dict_info['resume_import'] = '自动'
        dict_info['resume_name'] = file_name
        dict_info['job_name'] = job_name
        dict_info['crt_personnel'] = 'zjx'
        dict_info['resume_id'] = resume_id
        dict_info['md5'] = md5
        dict_info['skills_objs'] = []

        data = info.get("data")
        user_info = data.get("basicInfoForm")

        dict_info["name"] = data.get("showName")
        dict_info["introduce"] = data.get("resSelfassess")
        dict_info["avatar_url"] = data.get("portraitUrl")
        profession_info = data.get("professionInfo")
        if profession_info:
            now_salary = profession_info.get("resNowSalary")
            now_salary_month = profession_info.get("resNowSalaryStatus")
            dict_info["work_salary"] = f"{now_salary}x{now_salary_month}"
            dict_info["work_salary_min"] = now_salary

        expect_info = data.get("resExpectInfoDtos")
        lang_info = data.get("languageFormList")
        skill_info = data.get("skillLables")
        edu_info = data.get("eduExpFormList")
        project_info = data.get("projectExpFormList")

        if user_info:
            LpExtract.extract_base_info(user_info, dict_info)
        if expect_info:
            LpExtract.extract_expect_info(expect_info, dict_info)
        if lang_info:
            LpExtract.extract_lang_info(lang_info, dict_info)
        if skill_info:
            LpExtract.extract_skill_info(skill_info, dict_info)
        if edu_info:
            LpExtract.extract_edu_info(edu_info, dict_info)
        if work_info:
            LpExtract.extract_work_info(work_info, dict_info)
        if project_info:
            LpExtract.extract_proj_info(project_info, dict_info)
        """
        for k, v in dict_info.items():
            if type(v) == list:
                print(f"k: {k}")
                for _ in v:
                    print(_)
            else:
                print(k, v, type(v))
        """
        
        resp_json = CrawlException.convert_obj_to_str(dict_info)
        edu_tags, job_tags, proj_tags = CrawlException.get_resume_tags_info(resp_json, "test")
        dict_info['edu_tags'] = edu_tags
        dict_info['job_tags'] = job_tags
        dict_info['proj_tags'] = proj_tags

        return dict_info


class Job51Extract:
    @staticmethod
    def extract_base_info(response, dict_info):
        dict_info['resume_id'] = response['resumeid']
        dict_info['name'] = response['username']
        dict_info['email'] = response['email']
        dict_info['age'] = response['displayage'].strip("岁")
        dict_info['gender'] = response['sex']
        dict_info['city'] = response['area']
        dict_info['introduce'] = response['selfintro']
        dict_info['polit_status'] = response['politics_status']
        dict_info['work_year'] = response['workyear']
        dict_info['resume_source'] = '前程无忧'
        dict_info['resume_import'] = '自动'
        dict_info['resume_url'] = 'https://ehire.51job.com/Revision/talent/resume/detail?resumeId=' + response[
            'resumeid']
        dict_info['crt_personnel'] = 'ysf'
        dict_info['crt_time'] = datetime.utcnow()
        str_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S:%f")
        _id = str_now.replace("-", "").replace(" ", "").replace(":", "")[:17] + str(random.randint(100, 999))
        md5hash = hashlib.md5()
        md5hash.update(response['resumeid'].encode('utf-8'))
        md5 = md5hash.hexdigest()
        dict_info['md5'] = md5
        dict_info['_id'] = _id

    @staticmethod
    def getrecent_work_info(response, dict_info):
        dict_info['work_position'] = response['recentwork']['workname']
        dict_info['work_company'] = response['recentwork']['workcompany']
        dict_info['work_industry'] = response['recentwork']['workindustry']

    @staticmethod
    def gethighestdegree(response, dict_info):
        highest_degree = response.get('highestdegree')
        if highest_degree:
            dict_info['college'] = highest_degree.get('degreeschool')
            dict_info['major'] = highest_degree.get('degreemajor')
            dict_info['degree'] = highest_degree.get('degree')

    @staticmethod
    def getjobintent(response, dict_info):
        jobintentionlist = response['jobintention']
        tmparry = []
        for jobintention in jobintentionlist:
            tmp = {}
            tmp['expect_job'] = jobintention['expectfuncname']
            tmp['expect_industry'] = jobintention['expectposition']
            expectarea = jobintention.get('expectarea')
            if expectarea:
                if len(expectarea) >= 1:
                    tmp['expect_jlocation'] = expectarea[0]['provincecity']
            expect_salary = Updata_db.update_job_intent_salary(jobintention['displayexpectsalary'])
            tmp['expect_salary'] = expect_salary
            if isinstance(expect_salary, int):
                expect_salary_min = expect_salary
                expect_salary_max = None
            elif '-' in expect_salary:
                expect_salary_min = expect_salary.split('-')[0]
                expect_salary_max = expect_salary.split('-')[1]
            else:
                expect_salary_min = expect_salary
                expect_salary_max = None
            tmp['expect_salary_min'] = expect_salary_min
            tmp['expect_salary_max'] = expect_salary_max
            tmp['expect_jnature'] = jobintention['seektype']
            tmparry.append(tmp)
        dict_info['job_intent'] = tmparry

    @staticmethod
    def geteducationobjs(response, dict_info):
        educationlist = response['education']
        tmparr = []
        for education in educationlist:
            tmp = {}
            tmp['edu_college'] = education['schoolname']
            tmp['start_date'] = education['timefrom']
            tmp['end_date'] = education['timeto']
            tmp['edu_major'] = education['major']
            tmp['edu_degree'] = education['degree']
            tmparr.append(tmp)
        dict_info['education_objs'] = tmparr

    @staticmethod
    def getjobobjs(response, dict_info):
        joblist = response['work']
        tmparr = []
        for job in joblist:
            tmp = {}
            tmp['start_date'] = job['timefrom']
            tmp['end_date'] = job['timeto']
            tmp['job_cpy'] = job['compname']
            tmp['job_position'] = job['position']
            tmp['job_cpy_nature'] = job['companytype']
            tmp['job_cpy_size'] = job['companysize']
            tmp['job_industry'] = job['workindustry']
            tmp['job_content'] = job['workdescribe']
            tmparr.append(tmp)
        dict_info['job_exp_objs'] = tmparr

    @staticmethod
    def getprojectobjs(response, dict_info):
        prolist = response['project']
        tmparr = []
        for pro in prolist:
            tmp = {}
            tmp['start_date'] = pro['timefrom']
            tmp['end_date'] = pro['timeto']
            tmp['proj_name'] = pro["projectname"]
            tmp['proj_cpy'] = pro['compname']
            tmp['proj_content'] = pro['describe']
        dict_info['proj_exp_objs'] = tmparr

    @staticmethod
    def getskillobjs(response, dict_info):
        skilllist = response['itskill']
        tmparr = []
        for skill in skilllist:
            tmp = {}
            tmp['skills_name'] = skill['ittype']
            tmp['skills_level'] = skill['ability']
            tmparr.append(tmp)
        dict_info['skills_objs'] = tmparr

    @staticmethod
    def gettrainobjs(response, dict_info):
        trainlist = response['train']
        tmparr = []
        for train in trainlist:
            tmp = {}
            tmp['start_date'] = train['timefrom']
            tmp['end_date'] = train['timeto']
            tmp['train_org'] = train['trainagency']
            tmp['train_loc'] = train['trainplace']
            tmp['train_cont'] = train['traindescribe']
            tmparr.append(tmp)
        dict_info['training_objs'] = tmparr

    @staticmethod
    def extract_info(response, file_name, job_name):
        dict_info = {}
        dict_info['resume_name'] = file_name
        dict_info['job_name'] = job_name
        dict_info['skills_objs'] = []
        Job51Extract.extract_base_info(response, dict_info)
        Job51Extract.getrecent_work_info(response, dict_info)
        Job51Extract.gethighestdegree(response, dict_info)
        Job51Extract.getjobintent(response, dict_info)
        Job51Extract.geteducationobjs(response, dict_info)
        Job51Extract.getjobobjs(response, dict_info)
        Job51Extract.getprojectobjs(response, dict_info)
        Job51Extract.getskillobjs(response, dict_info)
        Job51Extract.gettrainobjs(response, dict_info)

        resp_json = CrawlException.convert_obj_to_str(dict_info)
        edu_tags, job_tags, proj_tags = CrawlException.get_resume_tags_info(resp_json, "test")
        dict_info['edu_tags'] = edu_tags
        dict_info['job_tags'] = job_tags
        dict_info['proj_tags'] = proj_tags

        return dict_info


if __name__ == "__main__":
    with open("E:\\1.json", "r", encoding="utf8") as f:
        info = json.load(f)
    Job51Extract.extract_info(info, file_name="1", job_name="test")