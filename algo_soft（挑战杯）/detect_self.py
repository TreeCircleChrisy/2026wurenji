import argparse
import csv
import os
import platform
import sys
from yolo.yolov5.detect_self import run
from yolo.yolov5.detect_self import detect
from yolo.yolov5.detect_self import parse_opt
import cv2
def detect_self_once(img_source,weight_path='D:/刘天驰/750项目/代码/algo_soft/yolo/yolov5/dota.pt',save_path='D:/刘天驰/750项目/代码/algo_soft/yolo/yolov5/runs'):
    opt = parse_opt()
    opt.source=img_source
    opt.save_txt=1
    opt.weights=weight_path
    opt.project=save_path
    opt.conf_thres=0.5
    im0, det=detect(opt)
    x1_true=[]
    x2_true=[]
    y1_true=[]
    y2_true=[]
    conf_true=[]
    cls_true=[]
    for i in range(len(det)):
        x1=det[i][0]
        y1=det[i][1]
        x2=det[i][2]
        y2=det[i][3]
        conf=det[i][4]
        cls=det[i][5]
        #print(x1,y1,x2,y2,conf,cls)
    #print(im0.shape)
        x1_true.append(im0.shape[0]/640*x1)
        x2_true.append(im0.shape[0]/640*x2)
        y1_true.append(im0.shape[1]/640*y1)
        y2_true.append(im0.shape[1]/640*y2)
        conf_true.append(conf)
        cls_true.append(cls)
    return x1_true,y1_true,x2_true,y2_true,conf_true,cls_true,im0
        #print(det[i])
if __name__ == "__main__":
    img_source="D:/刘天驰/750项目/代码/algo_soft/images/combined_image.jpg"
    weight_path="D:/刘天驰/750项目/代码/algo_soft/yolo/yolov5/yolov5s.pt"
    save_path="D:/刘天驰/750项目/代码/algo_soft/runs"
    x1,y1,x2,y2,conf,cls,im0=detect_self_once(img_source,weight_path,save_path)
    # cv2.imshow('1', im0)
    # cv2.waitKey(1)