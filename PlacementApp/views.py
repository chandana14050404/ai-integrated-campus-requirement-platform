from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
import os
import pickle
import pymysql
import os
from django.core.files.storage import FileSystemStorage
from datetime import date
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
import pymysql
import os


global uname, correct

def getCompany(job_id):
    company = ""
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select company_name from jobs where job_id='"+str(job_id)+"'")
        rows = cur.fetchall()
        for row in rows:
            company = row[0]
            break
    return company

def getScore(student_name):
    score = ""
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select score from profile where student_name='"+student_name+"'")
        rows = cur.fetchall()
        for row in rows:
            score = row[0]
            break
    return score

def ViewPerformance(request):
    if request.method == 'GET':
        global uname
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Job ID</th><th><font size="3" color="black">Student Name</th>'
        output+='<th><font size="3" color="blue">Status</th><th><font size="3" color="blue">Exam Score</th></tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select * FROM applyjob")
            rows = cur.fetchall()
            for row in rows:
                company = getCompany(row[0])
                score = getScore(row[1])
                if company == uname:
                    output+='<tr><td><font size="3" color="black">'+str(row[0])+'</td><td><font size="3" color="black">'+str(row[1])+'</td>'
                    output+='<td><font size="3" color="black">'+str(row[2])+'</td><td><font size="3" color="black">'+str(score)+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'CompanyScreen.html', context)
    

def ViewFeedback(request):
    if request.method == 'GET':
        global uname
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Student name</th><th><font size="3" color="black">Challenges Feedback</th>'
        output+='</tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select * from feedback")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr><td><font size="3" color="black">'+str(row[0])+'</td><td><font size="3" color="black">'+str(row[1])+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'TPOScreen.html', context) 

def JobStatus(request):
    if request.method == 'GET':
        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        output = ''
        output += '<table border=1 align=center width=100%>'
        output += '<tr><th><font size="3" color="black">Job ID</th>'
        output += '<th><font size="3" color="black">Student Name</th>'
        output += '<th><font size="3" color="blue">Status</th></tr>'

        con = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        with con:
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM applyjob WHERE student_name=%s",
                (uname,)
            )
            rows = cur.fetchall()

            for row in rows:
                output += '<tr>'
                output += '<td><font size="3" color="black">' + str(row[0]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[1]) + '</td>'
                output += '<td><font size="3" color="black">' + str(row[2]) + '</td>'
                output += '</tr>'

        output += "</table></br></br></br></br>"

        context = {'data': output}
        return render(request, 'StudentScreen.html', context)

def checkApplicationStatus(job_id, uname):
    status = "none"

    con = pymysql.connect(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='root',
        database='placement',
        charset='utf8'
    )

    with con:
        cur = con.cursor()
        cur.execute(
            "SELECT student_name FROM applyjob WHERE job_id=%s AND student_name=%s",
            (job_id, uname)
        )

        rows = cur.fetchall()

        for row in rows:
            status = "already applied"

    return status

def runKNNML(skills, uname):
    recommendation = []
    b = skills.split(",")

    con = pymysql.connect(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='root',
        database='placement',
        charset='utf8'
    )

    with con:
        cur = con.cursor()
        cur.execute("SELECT * FROM jobs")
        rows = cur.fetchall()

        for row in rows:
            job_id = str(row[0])

            status = checkApplicationStatus(job_id, uname)

            if status == "none":
                company = row[1]
                desc = row[2]
                salary = row[3]
                job_post_date = row[4]
                last_date = row[5]
                required_skills = row[6]

                a = required_skills.split(",")

                knn_predict = len(set(a).intersection(b)) / float(len(set(a)))

                if knn_predict > 0:
                    recommendation.append([
                        job_id,
                        company,
                        desc,
                        salary,
                        job_post_date,
                        last_date,
                        required_skills,
                        knn_predict
                    ])

    recommendation.sort(key=lambda x: x[7], reverse=True)

    return recommendation

def ExamTestAction(request):
    if request.method == 'POST':

        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        correct = request.session.get('correct_answers')

        if correct is None:
            return render(request, 'StudentScreen.html', {
                'data': 'Session expired. Please apply again.'
            })

        job_id = request.POST.get('job', False)

        total = 0

        for i in range(len(correct)):

            user_answer = request.POST.get("t" + str(i + 1), False)

            correct_answer = correct[i]

            if correct_answer == user_answer:
                total += 1

        if total > 0:
            total = total / len(correct)

        if total > 0.80:
            status = "Selected"
        else:
            status = "Rejected"

        db_connection = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        db_cursor = db_connection.cursor()

        update_query = """
        UPDATE profile
        SET score=%s
        WHERE student_name=%s
        """

        db_cursor.execute(update_query, (str(total), uname))

        db_connection.commit()

        insert_query = """
        INSERT INTO applyjob
        VALUES (%s, %s, %s)
        """

        db_cursor.execute(insert_query, (job_id, uname, status))

        db_connection.commit()

        context = {
            'data': '<font size=3 color=blue>Your total marks = ' + str(total) + '</font>'
        }

        return render(request, 'StudentScreen.html', context)    

def ApplyJob(request):
    if request.method == 'GET':

        job_id = request.GET.get('id', False)

        output = '<tr><td><font size="3" color="black">Job ID'
        output += '<input name="job" type="text" size="15" value="' + job_id + '"></td></tr>'

        correct = []

        i = 0

        con = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        with con:
            cur = con.cursor()
            cur.execute("SELECT * FROM questions")
            rows = cur.fetchall()

            for row in rows:

                question = row[0]
                a = row[1]
                b = row[2]
                c = row[3]
                d = row[4]
                answer = row[5]

                output += '<tr><td><font size="4" color="black">Question = ' + question + '</font></td></tr>'

                output += '<tr><td><font size="3" color="black">' + a + '</font>'
                output += '<input type="radio" name="t' + str(i + 1) + '" value="A"/></td></tr>'

                output += '<tr><td><font size="3" color="black">' + b + '</font>'
                output += '<input type="radio" name="t' + str(i + 1) + '" value="B"/></td></tr>'

                output += '<tr><td><font size="3" color="black">' + c + '</font>'
                output += '<input type="radio" name="t' + str(i + 1) + '" value="C"/></td></tr>'

                output += '<tr><td><font size="3" color="black">' + d + '</font>'
                output += '<input type="radio" name="t' + str(i + 1) + '" value="D"/></td></tr>'

                correct.append(answer)

                i += 1

                output += '<tr><td></td></tr><tr><td></td></tr>'

        # store answers in session
        request.session['correct_answers'] = correct

        context = {'data1': output}

        return render(request, 'ExamTest.html', context) 

def Recommendation(request):
    if request.method == 'GET':
        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        skills = ""

        con = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        with con:
            cur = con.cursor()
            cur.execute(
                "SELECT skills FROM profile WHERE student_name=%s",
                (uname,)
            )
            rows = cur.fetchall()

            for row in rows:
                skills = row[0]
                break

        recommendation = runKNNML(skills, uname)

        output = ''
        output += '<table border=1 align=center width=100%><tr><th><font size="3" color="black">Job ID</th>'
        output += '<th><font size="3" color="black">Company Name</th><th><font size="3" color="black">Job Description</th>'
        output += '<th><font size="3" color="black">Salary</th><th><font size="3" color="black">Job Posted date</th>'
        output += '<th><font size="3" color="black">Last Applicant Date</th><th><font size="3" color="black">Required Skills</th>'
        output += '<th><font size="3" color="black">KNN Recommendation Probability</th><th><font size="3" color="blue">Apply Job</th>'
        output += '</tr>'

        for recommend in recommendation:
            output += '<tr><td><font size="3" color="black">' + recommend[0] + '</td>'
            output += '<td><font size="3" color="black">' + str(recommend[1]) + '</td>'
            output += '<td><font size="3" color="black">' + recommend[2] + '</td>'
            output += '<td><font size="3" color="black">' + str(recommend[3]) + '</td>'
            output += '<td><font size="3" color="black">' + recommend[4] + '</td>'
            output += '<td><font size="3" color="black">' + str(recommend[5]) + '</td>'
            output += '<td><font size="3" color="black">' + recommend[6] + '</td>'
            output += '<td><font size="3" color="black">' + str(recommend[7]) + '</td>'
            output += '<td><a href="ApplyJob?id=' + recommend[0] + '"><font size=3 color=red>Click Here to Apply</font></a></td></tr>'

        output += "</table></br></br></br></br>"

        context = {'data': output}
        return render(request, 'StudentScreen.html', context)     

def Feedback(request):
    if request.method == 'GET':
       return render(request, 'Feedback.html', {})

def FeedbackAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        feedback = request.POST.get('t1', False)

        db_connection = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        db_cursor = db_connection.cursor()

        sql = "INSERT INTO feedback VALUES(%s, %s)"

        db_cursor.execute(sql, (uname, feedback))
        db_connection.commit()

        status = "<font size=3 color=blue>Your feedback accepted successfully</font>"

        context = {'data': status}
        return render(request, 'Feedback.html', context)

def AddQuestion(request):
    if request.method == 'GET':
       return render(request, 'AddQuestion.html', {})  

def PostJob(request):
    if request.method == 'GET':
       return render(request, 'PostJob.html', {})    

def CompanyLogin(request):
    if request.method == 'GET':
       return render(request, 'CompanyLogin.html', {})    

def TPOLogin(request):
    if request.method == 'GET':
       return render(request, 'TPOLogin.html', {})

def StudentLogin(request):
    if request.method == 'GET':
       return render(request, 'StudentLogin.html', {})

def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})    

def index(request):
    if request.method == 'GET':
        return render(request, 'index.html', {})   

def TPOLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        index = 0
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select * FROM register where username='"+username+"' and password='"+password+"' and usertype='TPO'")
            rows = cur.fetchall()
            for row in rows:
                uname = username
                utype = row[0]
                index = 1
                break		
        if index == 1:
            context= {'data':'<font size=3 color=blue>Welcome '+username+"</font>"}
            return render(request, 'TPOScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'TPOLogin.html', context)        
    
def CompanyLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        index = 0
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select * FROM register where username='"+username+"' and password='"+password+"' and usertype='Company'")
            rows = cur.fetchall()
            for row in rows:
                uname = username
                utype = row[0]
                index = 1
                break		
        if index == 1:
            context= {'data':'<font size=3 color=blue>Welcome '+username+"</font>"}
            return render(request, 'CompanyScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'CompanyLogin.html', context)

def StudentLoginAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)

        index = 0

        con = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        with con:
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM register WHERE username=%s AND password=%s AND usertype=%s",
                (username, password, 'Student')
            )
            rows = cur.fetchall()

            for row in rows:
                request.session['uname'] = username
                index = 1
                break

        if index == 1:
            context = {'data': '<font size=3 color=blue>Welcome ' + username + '</font>'}
            return render(request, 'StudentScreen.html', context)
        else:
            context = {'data': 'login failed'}
            return render(request, 'StudentLogin.html', context)        


def RegisterAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1')
        password = request.POST.get('t2')
        contact = request.POST.get('t3')
        email = request.POST.get('t4')
        address = request.POST.get('t5')
        utype = request.POST.get('t6')

        try:
            con = pymysql.connect(
                host='127.0.0.1',
                port=3306,
                user='root',
                password='root',
                database='placement',
                charset='utf8'
            )

            cur = con.cursor()

            # Check if username already exists
            cur.execute(
                "SELECT username FROM register WHERE username=%s",
                (username,)
            )

            if cur.fetchone():
                status = username + " username already exists"
            else:
                cur.execute(
                    "INSERT INTO register VALUES(%s,%s,%s,%s,%s,%s)",
                    (username, password, contact, email, address, utype)
                )
                con.commit()

                status = "<font size=3 color=blue>Signup process successfully completed</font>"

        except Exception as e:
            print("DATABASE ERROR:", e)
            status = str(e)

        finally:
            con.close()

        context = {'data': status}
        return render(request, 'Register.html', context)

def AddQuestionAction(request):
    if request.method == 'POST':
        global uname
        question = request.POST.get('t1', False)
        a = request.POST.get('t2', False)
        b = request.POST.get('t3', False)
        c = request.POST.get('t4', False)
        d = request.POST.get('t5', False)
        answer = request.POST.get('t6', False)
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        db_cursor = db_connection.cursor()
        student_sql_query = "INSERT INTO questions VALUES('"+question+"','"+a+"','"+b+"','"+c+"','"+d+"','"+answer+"')"
        db_cursor.execute(student_sql_query)
        db_connection.commit()
        status = "<font size=3 color=blue>Question details added successfully</font>"
        context= {'data': status}
        return render(request, 'AddQuestion.html', context)    

def PostJobAction(request):
    if request.method == 'POST':
        global uname
        description = request.POST.get('t1', False)
        salary = request.POST.get('t2', False)
        apply_date = request.POST.get('t3', False)
        skills = request.POST.getlist('t4')
        skills = ','.join(skills)
        status = "error in adding job details"
        job_id = ""
        post_date = str(date.today()) 
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select max(job_id) FROM jobs")
            rows = cur.fetchall()
            for row in rows:
                job_id = row[0]
                break
        if job_id is not None:
            job_id = str(job_id + 1)
        else:
            job_id = "1"
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'placement',charset='utf8')
        db_cursor = db_connection.cursor()
        student_sql_query = "INSERT INTO jobs VALUES('"+job_id+"','"+uname+"','"+description+"','"+salary+"','"+post_date+"','"+apply_date+"','"+skills+"')"
        db_cursor.execute(student_sql_query)
        db_connection.commit()
        status = "<font size=3 color=blue>Job details added successfully with JOB ID = "+job_id+"</font>"
        context= {'data': status}
        return render(request, 'PostJob.html', context)

def UpdateProfile(request):
    if request.method == 'GET':
        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        index = 0

        con = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        with con:
            cur = con.cursor()
            cur.execute(
                "SELECT student_name FROM profile WHERE student_name=%s",
                (uname,)
            )
            rows = cur.fetchall()

            for row in rows:
                index = 1
                break

        if index == 0:
            return render(request, 'UpdateProfile.html', {})
        else:
            return render(request, 'ModifyProfile.html', {})

from django.core.files.storage import FileSystemStorage
import os

def UpdateProfileAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        qualification = request.POST.get('t1', False)
        percentage = request.POST.get('t2', False)
        passout = request.POST.get('t3', False)
        experience = request.POST.get('t4', False)

        uploaded_file = request.FILES.get('t5')

        if uploaded_file is None:
            return render(request, 'UpdateProfile.html', {
                'data': '<font size=3 color=red>Please upload resume</font>'
            })

        fname = os.path.basename(uploaded_file.name)
        fname = fname.replace(":", "_")

        skills = request.POST.getlist('t6')
        skills = ','.join(skills)

        resume_folder = 'PlacementApp/static/resumes/'

        if not os.path.exists(resume_folder):
            os.makedirs(resume_folder)

        fs = FileSystemStorage(location=resume_folder)

        if fs.exists(fname):
            fs.delete(fname)

        fs.save(fname, uploaded_file)

        db_connection = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        db_cursor = db_connection.cursor()

        student_sql_query = """
            INSERT INTO profile 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            uname,
            qualification,
            percentage,
            passout,
            experience,
            fname,
            skills,
            '0'
        )

        db_cursor.execute(student_sql_query, values)
        db_connection.commit()

        if db_cursor.rowcount == 1:
            status = '<font size=3 color=blue>Profile successfully Updated</font>'
        else:
            status = '<font size=3 color=red>Error in updating profile</font>'

        context = {'data': status}
        return render(request, 'StudentScreen.html', context)

def ModifyProfileAction(request):
    if request.method == 'POST':

        uname = request.session.get('uname')

        if uname is None:
            return render(request, 'StudentLogin.html', {
                'data': 'Please login first'
            })

        experience = request.POST.get('t1', False)

        uploaded_file = request.FILES.get('t2')

        fname = uploaded_file.name

        skills = request.POST.getlist('t3')
        skills = ','.join(skills)

        db_connection = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='root',
            database='placement',
            charset='utf8'
        )

        db_cursor = db_connection.cursor()

        sql = """
        UPDATE profile
        SET experience=%s,
            resume=%s,
            skills=%s
        WHERE student_name=%s
        """

        values = (experience, fname, skills, uname)

        db_cursor.execute(sql, values)
        db_connection.commit()

        status = "<font size=3 color=blue>Profile successfully updated</font>"

        context = {'data': status}

        return render(request, 'StudentScreen.html', context)



                      
