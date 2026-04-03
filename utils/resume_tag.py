# -*- coding: utf-8 -*-

import base64
import requests
import urllib3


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
        response = session.post(url, json=data, headers=headers, verify=False)
    except:
        for i in range(5):
            response = session.post(url, headers=headers, verify=False)
            if response.status_code == 200:
                break

    if response.status_code != 200:  # 确保返回码是200
        return edu_tags, job_tags, proj_tags
    else:
        urllib3.disable_warnings()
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


def convert_obj_to_str(obj):
    result = ""
    for key, value in obj.items():
        if k_v.get(key):
            key = k_v.get(key)
        else:
            continue
        if isinstance(value, list):
            result += f"{key}\n"
            for item in value:
                result += convert_obj_to_str(item)
        elif isinstance(value, dict):
            result += convert_obj_to_str(value)
        else:
            result += f"{key} {value}\n"
    return result.strip()


if __name__ == "__main__":
    data = {
        "_id": "20230517162015921419",
        "resume_id": "319316913",
        "name": "李月",
        "gender": "",
        "age": "29",
        "work_year": "6",
        "city": " 深圳 ",
        "work_status": " 积极找工作 ",
        "email": None,
        "phone": None,
        "crt_time": "2023-05-17T16:20:15.921+0000",
        "resume_source": "前程无忧",
        "resume_import": "自动",
        "resume_name": "1683625899_上位机qt.html",
        "relation_position": "上位机qt",
        "md5": "d82f30f7b2388f91024c282b28b30cd9",
        "crt_personnel": "ysf",
        "work_position": "qt（1年6个月）",
        "work_company": "深圳鹏行智能研究有限公司",
        "college": "湖南工学院",
        "major": "自动化",
        "degree": "本科",
        "college_type": "0",
        "college_rank": "677",
        "education_objs": [
            {
                "edu_college": "湖南工学院",
                "start_date": "2013.09",
                "end_date": "2017.06",
                "edu_degree": "本科",
                "edu_major": "自动化",
                "edu_college_type": "0",
                "edu_college_rank": "677"
            }
        ],
        "job_exp_objs": [
            {
                "job_cpy": "深圳鹏行智能研究有限公司",
                "job_position": "qt",
                "start_date": "2021.11",
                "end_date": "2023.05",
                "job_cpy_nature": None,
                "job_cpy_size": None,
                "job_industry": None,
                "job_content": "1.基于 CAN FD 协议的电机上位机工具开发2.基于 EtherCAT 协议和 CIA402 协议的电机的上位机调试软件3.设备的OTA"
            },
            {
                "job_cpy": "深圳市欧铠智能机器人股份有限公司",
                "job_position": "软件工程师",
                "start_date": "2017.07",
                "end_date": "2023.05",
                "job_cpy_nature": "创业公司",
                "job_cpy_size": "50-150人",
                "job_industry": "计算机软件",
                "job_content": "项目上位机软件开发(需求对接，框架设计，项目实施)"
            }
        ],
        "proj_exp_objs": [
            {
                "proj_name": "AGV中央控制系统",
                "start_date": "2018.01 ",
                "end_date": "2023.05",
                "proj_cpy": None,
                "proj_content": "Qt ,c++Graphics view 2D视图 ，自定义控件设计，实时显示AGV状态位置等信息(代理，model/view)，nodeedit 功能模块蓝图设计 （类蓝图设计）可动态编辑地图，A*算法具有友好交互界面可实时调度上百台AGV进行仓储作业"
            }
        ],
        "training_objs": [

        ],
        "skills_objs": [
            {
                "skills_name": "C/C++",
                "skills_level": "熟练"
            }
        ],
        "cache_age": "29岁",
        "cache_work_year": "6年经验",
        "resume_url": "https://ehire.51job.com/Revision/talent/resume/detail?resumeId=319316913",
        "job_intent": [
            {
                "expect_job": "QT上位机软件开发",
                "expect_salary": "25000-40000",
                "expect_jlocation": "深圳",
                "expect_jnature": "全职",
                "expect_salary_min": 25000,
                "expect_salary_max": 40000
            },
            {
                "expect_job": "C++开发工程师",
                "expect_salary": "25000-40000",
                "expect_jlocation": "深圳",
                "expect_jnature": "全职",
                "expect_salary_min": 25000,
                "expect_salary_max": 40000
            }
        ]
    }
    resp_json = convert_obj_to_str(data)
    edu_tags, job_tags, proj_tag = get_resume_tags_info(resp_json, "test")
    print(f"edu: {edu_tags}\njob: {job_tags}\nproj: {proj_tag}")
