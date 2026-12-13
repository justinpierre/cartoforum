import secrets

import requests
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from cartoforum_api.orm_classes import Group, Users, UsersGroups, sess


oauth = Blueprint('oauth', __name__)

PROVIDERS = {
    'google': {
        'authorize_url': 'https://accounts.google.com/o/oauth2/v2/auth',
        'token_url': 'https://oauth2.googleapis.com/token',
        'profile_url': 'https://openidconnect.googleapis.com/v1/userinfo',
        'scope': 'openid email profile',
    },
    'facebook': {
        'authorize_url': 'https://www.facebook.com/v19.0/dialog/oauth',
        'token_url': 'https://graph.facebook.com/v19.0/oauth/access_token',
        'profile_url': 'https://graph.facebook.com/me?fields=id,name,email',
        'scope': 'email,public_profile',
    },
}


def _provider_config(provider):
    if provider == 'google':
        return current_app.config['GOOGLE_OAUTH_CLIENT_ID'], current_app.config['GOOGLE_OAUTH_CLIENT_SECRET']
    return current_app.config['FACEBOOK_OAUTH_CLIENT_ID'], current_app.config['FACEBOOK_OAUTH_CLIENT_SECRET']


def _callback_url(provider):
    return url_for('oauth.callback', provider=provider, _external=True)


@oauth.route('/authorize/<provider>')
def authorize(provider):
    if provider not in PROVIDERS:
        return render_template('index.html'), 404

    client_id, _ = _provider_config(provider)
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    session['oauth_provider'] = provider
    session['oauth_groupid'] = request.args.get('group', type=int) or session.get('groupid')
    provider_config = PROVIDERS[provider]
    params = {
        'client_id': client_id,
        'redirect_uri': _callback_url(provider),
        'response_type': 'code',
        'scope': provider_config['scope'],
        'state': state,
    }
    response = requests.Request('GET', provider_config['authorize_url'], params=params).prepare()
    return redirect(response.url)


@oauth.route('/oauth/<provider>/callback')
def callback(provider):
    if provider not in PROVIDERS or request.args.get('state') != session.pop('oauth_state', None):
        flash('Authentication failed.')
        return redirect(url_for('index'))

    code = request.args.get('code')
    if not code:
        flash('Authentication was cancelled.')
        return redirect(url_for('index'))

    client_id, client_secret = _provider_config(provider)
    provider_config = PROVIDERS[provider]
    token_response = requests.post(provider_config['token_url'], data={
        'client_id': client_id,
        'client_secret': client_secret,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': _callback_url(provider),
    }, timeout=10)
    token_response.raise_for_status()
    access_token = token_response.json()['access_token']

    profile_response = requests.get(
        provider_config['profile_url'],
        headers={'Authorization': 'Bearer {}'.format(access_token)},
        timeout=10,
    )
    profile_response.raise_for_status()
    profile = profile_response.json()
    subject = str(profile['sub'] if provider == 'google' else profile['id'])
    email = profile.get('email')
    username = email.split('@')[0] if email else '{}_{}'.format(provider, subject)

    user = sess.query(Users).filter_by(auth_provider=provider, auth_subject=subject).first()
    if user is None:
        user = Users(username=username, email=email, password=None,
                     auth_provider=provider, auth_subject=subject)
        sess.add(user)
        sess.commit()

    session['userid'] = user.userid
    session['logged_in'] = True
    groupid = session.pop('oauth_groupid', None)
    if groupid:
        session['groupid'] = int(groupid)
        group = sess.query(Group).filter_by(groupid=groupid).first()
        if group and group.opengroup and not sess.query(UsersGroups).filter_by(
                userid=user.userid, groupid=groupid).first():
            sess.add(UsersGroups(userid=user.userid, groupid=groupid))
            sess.commit()

    return redirect(url_for('index'))
