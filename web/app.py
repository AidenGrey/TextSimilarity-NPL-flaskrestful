from flask import Flask, jsonify,request
from flask_restful import Api, Resource
from pymongo import MongoClient
import bcrypt
import spacy

client = MongoClient("mongodb://data:27017")
app =  Flask(__name__)
api = Api(app)

db = client.SimilarityDB
user = db["User"]

def user_exist(username):
    if user.count_documents({"username":username})== 0:
        return False
    else: 
        return True

def verifypw(username,password):
    if not user_exist(username):
        return False
    old_pw = user.find({"username": username})[0]['password']

    newhashedpw = bcrypt.hashpw(password.encode('utf8'))
    if newhashedpw == old_pw:
        return True
    else:
        return False

def counttoken(username):
    currenttk = user.find({'username': username})[0]['Credits']
    return currenttk

class Hi(Resource):
    def get(self):
        retJon = {
            "message" : "HI i am a text similarilty checker and i am running."
        }
        return jsonify(retJon)

class Register(Resource):
    def post(self):
        getdata = request.get_json()

        username = getdata["username"]
        password = getdata["password"]

        # if user_exist(username):
        #     retJson = {
        #         "status" : 301,
        #         "message" :'username is already exist'

        #     }
        #     return jsonify(retJson)
        hashedpw = bcrypt.hashpw(password.encode("utf8"), bcrypt.gensalt())

        user.insert_one({
            "username" : username,
            "password" : hashedpw,
            "Credits" : 10
        })
        retJson = {
            "status" : 200,
            "message" : "Succesfully Resgisted"
        }
        return jsonify(retJson)

class Detect(Resource):
    def post(self):
        getdata = request.get_json()

        username = getdata['username']
        password = getdata['password']
        text1 = getdata['text1']
        text2 = getdata['text2']

        if not user_exist(username):
            retJson = {
                'status' : 301,
                'message' : 'Username doesnt exist'
            }
            return jsonify(retJson)
        correctpw = verifypw(username,password)

        if not correctpw:
            retJson = {
                "status" : 302,
                "message" : "Invalid Password"
            }
            return jsonify(retJson)
        tokens_num = counttoken(username)

        if tokens_num <=0:
            retJson = {
                'status' : 303,
                "message":  "Not Enough Tokens, Contact Admin for a refill"
            }
            return jsonify(retJson)


        nlp = spacy.load('en_core_web_sm')

        text1 = nlp(text1)
        text2 = nlp(text2)

        ratio = text1.similarity(text2)

        retJson = {
            "status" : 200,
            "similarity score" : ratio,
            "message" : 'Succesfully'
        }
        user.update_one({
            "username" : username
        },{
            "$set" : {
                "Credits" : tokens_num-1
            }
        })

        return jsonify(retJson)


class Refill(Resource):
    def post(self):

        getdata = request.get_json()

        admin_name = getdata['admin_name']
        admin_pw = getdata['admin_pw']
        username = getdata['username']
        refill_Credits = getdata['refill amount']

        if not user_exist(admin_name):
            retJson = {
                'status' : 301,
                'message' : 'Invalid'
            }
            return jsonify(retJson)
        if not verifypw(admin_name,admin_pw):
            retJson = {
                'status' : 304,
                'message' : 'Invalid admin password'
            }
            return jsonify(retJson)
        currenttk = counttoken(username)
        user.update_one({'username':username},{
            '$set' : {
                'Credits' : currenttk + refill_Credits
            }
        })
        retJson = {
            'status' : 200,
            'message' : 'Refill Succesfull'
        }
        return jsonify(retJson)
api.add_resource(Register,'/register')
api.add_resource(Detect,'/detect')
api.add_resource(Refill,'/refill')
api.add_resource(Hi,'/hi')

if __name__ == "__main__":
    app.run(host = '0.0.0.0')
