# -*- coding: utf8 -*-

__author__ = 'justinpierre'
import os
import sys
sys.path.append(os.getenv('cf_home'))

from flask import render_template, request, session, Flask, jsonify
from flask_mail import Mail
import hashlib
from cartoforum_api import config
from orm_classes import Users, Group, sess, UsersGroups
from group_mgmt.cf_groups import cf_groups
from account_mgmt import invites
from account_mgmt.oauth import oauth
from account_mgmt.account import account
from cf_map.carto import carto
from cf_map.forum import forum



cfapp = Flask(__name__)
cfapp.register_blueprint(cf_groups)
cfapp.register_blueprint(carto)
cfapp.register_blueprint(forum)
cfapp.register_blueprint(account)
cfapp.register_blueprint(oauth)

mail = Mail(cfapp)
cfapp.config.update(
    DEBUG=True,
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USE_SSL=False,
    MAIL_USERNAME=config.mailusername,
    MAIL_PASSWORD=config.mailpassword
    )
cfapp.config.update(
    GOOGLE_OAUTH_CLIENT_ID=config.gid,
    GOOGLE_OAUTH_CLIENT_SECRET=config.gsecret,
    FACEBOOK_OAUTH_CLIENT_ID=config.facebook_id,
    FACEBOOK_OAUTH_CLIENT_SECRET=config.facebook_secret,
)
mail = Mail(cfapp)

cfapp.secret_key = config.secret_key
cfapp.config['SESSION_TYPE'] = 'filesystem'

@cfapp.route('/')
def index():
    if not session.get('logged_in'):
        return render_template('index.html')
    else:
        username = sess.query(Users).filter_by(userid=session['userid']).one().username
        return render_template('groupselect.html', username=username)

@cfapp.route('/login', methods=['POST'])
def do_login():
    for u in sess.query(Users).filter_by(username=request.form['username']):
        m = hashlib.sha256()
        m.update(request.form['password'].encode("utf-8"))
        hashpwd = m.hexdigest()
        if u.password.strip() == hashpwd or u.password.strip() == hashpwd[0:59]:
            session['logged_in'] = True
            session['userid'] = u.userid
        else:
            return render_template('index.html', login='failed')
    return index()

@cfapp.route('/_get_user_invites', methods=['GET'])
def get_user_invites():
    invreq = invites.get_user_invites(session['userid'])
    return jsonify(invites=invreq)


if __name__ == '__main__':
    cfapp.run(debug=True)
