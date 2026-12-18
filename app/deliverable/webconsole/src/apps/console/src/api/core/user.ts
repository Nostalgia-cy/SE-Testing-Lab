import type { UserInfo } from '@vben/types';

import type { ScUser } from '#/types/console';

import { requestClient } from '#/api/request';
import { Authority } from '#/enums';
import { FIXED_CASE_PATH } from '#/types/simulation';

/** 携带 SConnect 原始用户实体的 UserInfo */
export type ScUserInfo = UserInfo & { scUser: ScUser };

/**
 * 获取当前登录用户(GET /api/auth/user),并映射为 vben UserInfo
 */
export async function getUserInfoApi(): Promise<ScUserInfo> {
  const user = await requestClient.get<ScUser>('/auth/user');
  const realName =
    [user.firstName, user.lastName].filter(Boolean).join(' ') ||
    user.name ||
    user.email;
  return {
    avatar: user.additionalInfo?.avatar ?? '',
    desc: user.additionalInfo?.description ?? '',
    homePath:
      user.authority === Authority.SIMULATION_ENGINEER
        ? FIXED_CASE_PATH
        : '/home',
    realName,
    roles: [user.authority],
    scUser: user,
    token: '',
    userId: user.id?.id ?? '',
    username: user.email,
  };
}
