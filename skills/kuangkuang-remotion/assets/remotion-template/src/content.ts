// Narration and presenter are from a different creator. The reference is never a render input.
export const content = {
  width: 1080, height: 1920, fps: 30, durationInFrames: 513,
  presenter: 'presenter.mp4', narration: 'narration.wav',
  presenterLabel: '董老师聊就业',
  subtitles: [
    [0, 1.93, '第一家华电煤业集团'],
    [1.93, 4.13, '有很多不限制专业的岗位'],
    [4.13, 4.67, '第二家'],
    [4.67, 6.80, '中国石油天然气管网集团'],
    [6.80, 8.00, '简称国家管网'],
    [8.00, 9.10, '七险两金'],
    [9.10, 11.20, '这两家全部都是正式编制'],
    [11.20, 13.30, '上岸就是一辈子的铁饭碗'],
    [13.30, 15.10, '家长们不知道如何报名的'],
    [15.10, 16.10, '留言数字3'],
    [16.10, 17.10, '我来告诉你'],
  ] as const,
  chapters: ['第一家', '第二家'],
};
