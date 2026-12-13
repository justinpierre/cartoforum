import os
import sys
sys.path.append(os.getenv('cf_home'))
from cartoforum_api.orm_classes import sess
from flask import session, render_template
from cartoforum_api.orm_classes import Users



# @cfapp.route('/groupselect', methods=['POST'])
def group_select():
    user = sess.query(Users).filter_by(userid=session['userid']).one()
    username = user.username
    return render_template('groupselect.html', username=username)


# @cfapp.route('/logout', methods=['POST'])
def do_logout():
    session['logged_in'] = False
    session['userid'] = None
    # return app.index()



