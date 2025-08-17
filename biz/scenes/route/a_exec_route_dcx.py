from auto_easy import logger
from biz.scenes import *


class MapRouteConf:
    def __init__(self, map_l1, map_l2, map_l3,map_l4, dxc_level, dxc_map, dxc_sub_map, town_outdoor="",
                 od_d: Direction = Direction.RIGHT, od_dis=400,pic_mouse_move=None):
        self.map_l1 = map_l1
        self.map_l2 = map_l2
        self.map_l3 = map_l3
        self.dxc_level = dxc_level
        self.dxc_map = dxc_map
        self.dxc_sub_map = dxc_sub_map
        self.pic_mouse_move = pic_mouse_move
        self.town_outdoor = town_outdoor
        self.od_d = od_d
        self.od_dis = od_dis
        self.map_l4 = map_l4


class MapRoute:
    def __init__(self, conf: MapRouteConf):
        self.conf = conf

    def run(self, ctx: DNFCtx):
        logger.info(f'[地图导航] 从城镇进入到地下城')
        ctx.dxc_info.world_map_l1 = self.conf.map_l1
        ctx.dxc_info.world_map_l2 = self.conf.map_l2
        ctx.dxc_info.world_map_l3 = self.conf.map_l3
        ctx.dxc_info.dxc_level = self.conf.dxc_level
        ctx.dxc_info.dxc_map = self.conf.dxc_map
        ctx.dxc_info.dxc_sub_map = self.conf.dxc_sub_map

        map_route = ExecMapRoute(
            self.conf.map_l1, self.conf.map_l2, self.conf.map_l3, self.conf.map_l4,
            self.conf.town_outdoor, self.conf.od_d, self.conf.od_dis
        )
        ok = map_route.run(ctx)
        if not ok:
            return False

        dxc_route = ExecDXCRoute(self.conf.dxc_level, self.conf.dxc_map, self.conf.dxc_sub_map,self.conf.pic_mouse_move)
        ok = dxc_route.run(ctx)
        return ok


MapRoute_DHXBX = MapRoute(MapRouteConf(
    DT_YJZCTJ, DT_YJBZHD, DT_EJBZHSLC,'',
    DXCLevel.Level1, XZDXC_DHXBX, XZDXC_DHXBX5,
    town_outdoor=ZJM_HSLCMK
))

MapRoute_FYDSYC1 = MapRoute(MapRouteConf(
    DT_YJZCALDDL, DT_YJBZBEMEGGBB, DT_EJBZLL,DT_4FSDSYC,
    DXCLevel.Level1, XZDXC_FYDSYC, XZDXC_FYDSYC1T,
    town_outdoor=ZJM_LLMK,

))

MapRoute_ADGD1 = MapRoute(MapRouteConf(
    DT_YJZCTJ, DT_YJBZXBWFDD, DT_EJBZWFDD, DT_4KTLSLB,
    DXCLevel.Level3, XZDXC_JZADGD, XZDXC_JZADGD1,
    town_outdoor=ZJM_WFDDMK
))

MapRoute_KTLSLB = MapRoute(MapRouteConf(
    DT_YJZCTJ, DT_YJBZXBWFDD, DT_EJBZWFDD, DT_4KTLSLB,
    DXCLevel.Level1, XZDXC_KTLSLB, XZDXC_KTLSLB5,
    town_outdoor=ZJM_WFDDMK,
    pic_mouse_move=XZDXC_KTLSLB1
))
if __name__ == '__main__':
    init_auto_core(1)
    MapRoute_KTLSLB.run(DNFCtx())
# MapRoute_FYDSYC1.run(Ctx())
