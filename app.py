from flask import Flask, render_template, request,url_for,redirect,session
from flask_wtf import FlaskForm
from wtforms import PasswordField,StringField,EmailField,SubmitField
from wtforms.validators import DataRequired,Email,ValidationError
import bcrypt
import pickle

app = Flask(__name__)

app.secret_key="my-secret-key"



model=pickle.load(open("DecisionTreeClassifier.pkl", "rb"))
users = {}

class Registerform(FlaskForm):
    name=StringField("Name",validators=[DataRequired()])
    email=StringField("Email",validators=[DataRequired(),Email()])
    password=StringField("Password",validators=[DataRequired()])
    submit=SubmitField("Register")

@app.route("/register",methods=["GET","POST"])
def register():
    form= Registerform()
    if form.validate_on_submit():
        name=form.name.data
        email=form.email.data
        password=form.password.data

        hashed_password=bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())
        users[name] = hashed_password

        return redirect(url_for('login'))


    return render_template("register.html",form=form)


@app.route("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html")


@app.route("/login",methods=["GET","POST"])
def login():
    if request.method =="POST":
        username=request.form.get('username')
        password=request.form.get('password')

        if username in users:
            stored_password=users[username]
            if bcrypt.checkpw(password.encode('utf-8'), stored_password):
                session['user'] = username
                return redirect(url_for("home"))
            else:
                return "wrong password"
        else:
            return "user not found"
    return render_template('login.html')

@app.route("/logout")
def logout():
    session.pop('user',None)
    return redirect(url_for('login'))


@app.route("/predict",methods=["POST"])
def predict():
    if 'user' not in session:
        return redirect(url_for("login"))
    

    # gender=request.form.get('gender')

    # sex=1 if gender == "SEX" else 0
    # sex=1 if gender =="SEX" else 0

    education = request.form.get('education')

    edu_grad = 1 if education == "EDUCATION_Graduate school" else 0
    edu_high = 1 if education == "EDUCATION_High School" else 0
    edu_other = 1 if education == "EDUCATION_Others" else 0
    edu_uni  = 1 if education == "EDUCATION_University" else 0

    # Get marriage (radio)
    marriage = request.form.get('marriage')

    married = 1 if marriage == "Married" else 0
    single  = 1 if marriage == "Single" else 0

    data = [

        int(request.form['LIMIT_BAL']),
        int(request.form['SEX']),
        # sex,

        int(request.form['PAY_0']),
        int(request.form['PAY_2']),
        int(request.form['PAY_3']),
        int(request.form['PAY_4']),
        int(request.form['PAY_5']),
        int(request.form['PAY_6']),

        int(request.form['BILL_AMT1']),
        int(request.form['BILL_AMT2']),
        int(request.form['BILL_AMT3']),
        int(request.form['BILL_AMT4']),
        int(request.form['BILL_AMT5']),
        int(request.form['BILL_AMT6']),

        int(request.form['PAY_AMT1']),
        int(request.form['PAY_AMT2']),
        int(request.form['PAY_AMT3']),
        int(request.form['PAY_AMT4']),
        int(request.form['PAY_AMT5']),
        int(request.form['PAY_AMT6']),

        # int(request.form['EDUCATION_Graduate school']),
        # int(request.form['EDUCATION_High School']),
        # int(request.form['EDUCATION_Others']),
        # int(request.form['EDUCATION_University']),
        # int(request.form['MARRIAGE_Married']),
        # int(request.form['MARRIAGE_Single']),
        edu_grad,
        edu_high,
        edu_other,
        edu_uni,

        married,
        single
    ]

    prediction=model.predict([data])

    if prediction[0]==1 :
        result="Oops!  you may default on credit card payment"
    else:
        result="No Default Risk Detected"
    return render_template('result.html',result=result)

if __name__ == "__main__":
    app.run(debug=True)