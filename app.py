from __future__ import annotations

import csv
import os
from collections import Counter
from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DATA_FILE = "responses.csv"

DIMENSIONS = {
    "bond": {
        "name": "Gắn kết cộng đồng",
        "desired": "BOND",
        "other": "SOLO",
        "weight": 18,
        "high": "Có xu hướng coi trọng cảm giác thuộc về, dễ hòa nhập và có động lực khi được gắn với một tập thể có ý nghĩa.",
        "mid_high": "Khá dễ hòa nhập, nhìn chung hợp môi trường có kết nối nhưng vẫn giữ được không gian riêng hợp lý.",
        "mid": "Có thể hòa nhập nếu môi trường phù hợp, nhưng cần thời gian và trải nghiệm thực tế để gắn bó sâu hơn.",
        "mid_low": "Thiên về vận hành độc lập hơn là gắn vào một tập thể; cần kiểm chứng thêm khả năng hòa nhập lâu dài.",
        "low": "Nhu cầu gắn bó tập thể chưa mạnh; có thể làm tốt việc cá nhân nhưng chưa chắc hợp môi trường cần sự kết nối bền.",
        "interview": "Khi vào một tập thể mới, em thường làm gì để bắt nhịp và xây quan hệ với mọi người?",
        "risk": "Có thể khó gắn bó lâu nếu môi trường không tạo được cảm giác thân thuộc hoặc ý nghĩa chung.",
    },
    "init": {
        "name": "Chủ động đóng góp",
        "desired": "INIT",
        "other": "WAIT",
        "weight": 16,
        "high": "Thường không cần chờ giao việc quá rõ mới bắt đầu; có xu hướng tự tìm cách tham gia và đẩy việc tiến lên.",
        "mid_high": "Khá chủ động trong phạm vi thấy rõ, có thể tham gia tốt nếu mục tiêu chung đủ rõ ràng.",
        "mid": "Có thể chủ động ở một số hoàn cảnh, nhưng mức độ còn phụ thuộc người dẫn dắt hoặc cấu trúc công việc.",
        "mid_low": "Dễ rơi vào trạng thái chờ tín hiệu hoặc cần hướng dẫn rõ rồi mới bắt đầu.",
        "low": "Động lực khởi xướng chưa cao; nếu không có người kéo nhịp có thể đóng góp dưới mức tiềm năng.",
        "interview": "Khi chưa ai giao việc rõ ràng, em thường tự tìm việc hay chờ phân công? Cho một ví dụ cụ thể.",
        "risk": "Có thể chậm nhịp trong môi trường nhiều việc mở, cần người tự thấy việc và chủ động lấp chỗ trống.",
    },
    "hum": {
        "name": "Hợp tác khiêm tốn",
        "desired": "HUM",
        "other": "SHOW",
        "weight": 15,
        "high": "Có xu hướng điềm đạm, biết lắng nghe, dễ cộng tác và không quá nặng chuyện thể hiện cái tôi.",
        "mid_high": "Khá hợp tác, biết cân bằng giữa quan điểm cá nhân và nhịp chung của nhóm.",
        "mid": "Có nền tảng hợp tác tương đối, nhưng vẫn cần quan sát thêm khi vào môi trường có nhiều ý kiến mạnh.",
        "mid_low": "Có thể nghiêng về giữ quan điểm riêng hoặc cần được ghi nhận rõ mới thoải mái cộng tác.",
        "low": "Rủi ro xung đột nhịp nhóm hoặc khó phối hợp mềm với tập thể đa dạng kiểu người.",
        "interview": "Kể một lần em đổi ý hoặc điều chỉnh cách làm sau khi được người khác góp ý.",
        "risk": "Có thể tạo ma sát trong nhóm nếu gặp tình huống cần nhún, nhường nhịp hoặc chia công lao.",
    },
    "commit": {
        "name": "Bền bỉ và cam kết",
        "desired": "STEADY",
        "other": "FREE",
        "weight": 18,
        "high": "Có xu hướng giữ nhịp ổn định, đáng tin và phù hợp với môi trường cần sự hiện diện đều đặn theo thời gian.",
        "mid_high": "Khá ổn định, nếu đã nhận việc thường có ý thức theo đến cùng.",
        "mid": "Có thể cam kết nếu thấy ý nghĩa rõ, nhưng độ bền chưa chắc cao khi lịch cá nhân biến động.",
        "mid_low": "Thiên về linh hoạt và cảm hứng hơn là duy trì nhịp đều; cần kiểm chứng về tính gắn bó dài hơi.",
        "low": "Rủi ro lớn nhất là không giữ được nhịp tham gia đều hoặc ưu tiên thay đổi thất thường.",
        "interview": "Khi học tập, việc cá nhân và hoạt động tập thể cùng dồn lại, em sắp xếp thời gian như thế nào?",
        "risk": "Có thể vào tốt lúc đầu nhưng giảm hiện diện về sau nếu không có cơ chế tự giữ kỷ luật.",
    },
    "grow": {
        "name": "Nội lực học thuật và phát triển",
        "desired": "GROW",
        "other": "SETTLE",
        "weight": 18,
        "high": "Có xu hướng ham học, thích đào sâu, có tiềm năng phát triển chuyên môn và không ngại thử thách dài hạn.",
        "mid_high": "Nền tảng phát triển tốt, đủ khả năng đi xa nếu có môi trường và người dẫn phù hợp.",
        "mid": "Có tiềm năng nhưng động lực phát triển chưa thật sự nổi bật; cần nhìn thêm qua thành tích hoặc sản phẩm cụ thể.",
        "mid_low": "Thiên về đủ dùng, ưu tiên sự an toàn hơn là liên tục nâng chuẩn bản thân.",
        "low": "Động lực tự phát triển hoặc đào sâu chuyên môn chưa mạnh, chưa hợp nhóm cần nội lực học thuật dài hạn.",
        "interview": "Gần đây em tự học hoặc đào sâu thêm điều gì ngoài yêu cầu bắt buộc? Em học theo cách nào?",
        "risk": "Có thể tham gia tốt về mặt phong trào nhưng khó trở thành nòng cốt chuyên môn nếu thiếu động lực đào sâu.",
    },
    "care": {
        "name": "Xu hướng hỗ trợ người khác",
        "desired": "CARE",
        "other": "SELF",
        "weight": 15,
        "high": "Có xu hướng để ý người khác, sẵn sàng hỗ trợ và thấy ý nghĩa khi đóng góp cho trải nghiệm chung của tập thể.",
        "mid_high": "Khá quan tâm tới người khác, có thể trở thành kiểu thành viên dễ tạo cảm giác dễ chịu cho tập thể.",
        "mid": "Cân bằng giữa mục tiêu cá nhân và hỗ trợ xung quanh, cần xem môi trường có khơi được mặt này không.",
        "mid_low": "Thiên về ưu tiên phần việc và mục tiêu của bản thân hơn việc chủ động hỗ trợ người khác.",
        "low": "Tinh thần hỗ trợ tự nhiên chưa mạnh; có thể làm tốt việc riêng nhưng không nổi bật ở vai trò nâng đỡ cộng đồng.",
        "interview": "Khi thấy một bạn gặp khó mà chưa lên tiếng, em thường phản ứng thế nào?",
        "risk": "Có thể phù hợp ở vai trò cá nhân hơn là các vai trò cần sự quan tâm và phục vụ cộng đồng sinh viên.",
    },
}

QUESTIONS = [
    # bond
    {
        "id": 1,
        "dimension": "bond",
        "text": "Khi bước vào một môi trường mới, điều giúp bạn thấy dễ bắt nhịp hơn là:",
        "options": [
            {"value": "A", "text": "Sớm tìm được vài người để kết nối", "pole": "BOND"},
            {"value": "B", "text": "Tự ổn định nhịp của mình trước", "pole": "SOLO"},
        ],
    },
    {
        "id": 2,
        "dimension": "bond",
        "text": "Sau khi hoàn thành một việc quan trọng, bạn thường thấy vui hơn khi:",
        "options": [
            {"value": "A", "text": "Có người cùng chia sẻ cảm giác hoàn thành", "pole": "BOND"},
            {"value": "B", "text": "Tự mình thấy ổn là đủ", "pole": "SOLO"},
        ],
    },
    {
        "id": 3,
        "dimension": "bond",
        "text": "Sau một giai đoạn khá bận, cuối tuần lý tưởng của bạn nghiêng về:",
        "options": [
            {"value": "A", "text": "Có thời gian với những người quen thuộc", "pole": "BOND"},
            {"value": "B", "text": "Có khoảng riêng yên tĩnh", "pole": "SOLO"},
        ],
    },
    {
        "id": 4,
        "dimension": "bond",
        "text": "Khi một việc chung bị chậm nhịp, bạn thường:",
        "options": [
            {"value": "A", "text": "Muốn đồng bộ nhanh với mọi người để cùng kéo lại", "pole": "BOND"},
            {"value": "B", "text": "Tập trung làm chắc phần của mình trước", "pole": "SOLO"},
        ],
    },
    {
        "id": 5,
        "dimension": "bond",
        "text": "Trong một nhóm gắn bó lâu, điều khiến bạn thấy dễ chịu hơn là:",
        "options": [
            {"value": "A", "text": "Có những thói quen chung và sự gần gũi tự nhiên", "pole": "BOND"},
            {"value": "B", "text": "Mỗi người có khoảng riêng rõ ràng", "pole": "SOLO"},
        ],
    },
    {
        "id": 6,
        "dimension": "bond",
        "text": "Khi chuyển sang một nhóm mới, bạn thường:",
        "options": [
            {"value": "A", "text": "Để ý cách mọi người tương tác để hòa vào nhịp", "pole": "BOND"},
            {"value": "B", "text": "Giữ phong cách quen thuộc của mình trước", "pole": "SOLO"},
        ],
    },
    {
        "id": 7,
        "dimension": "bond",
        "text": "Điều nào đúng với bạn hơn:",
        "options": [
            {"value": "A", "text": "Cảm giác thuộc về một tập thể giúp mình có động lực hơn", "pole": "BOND"},
            {"value": "B", "text": "Chỉ cần việc có ý nghĩa là đủ, không cần cảm giác thuộc về quá nhiều", "pole": "SOLO"},
        ],
    },
    # init
    {
        "id": 8,
        "dimension": "init",
        "text": "Khi thấy có một việc đang bỏ ngỏ, phản xạ của bạn thường là:",
        "options": [
            {"value": "A", "text": "Tự nhặt lên làm một phần trước", "pole": "INIT"},
            {"value": "B", "text": "Chờ phân công hoặc tín hiệu rõ hơn", "pole": "WAIT"},
        ],
    },
    {
        "id": 9,
        "dimension": "init",
        "text": "Khi có một ý tưởng mới, bạn thường:",
        "options": [
            {"value": "A", "text": "Thử một phiên bản nhỏ càng sớm càng tốt", "pole": "INIT"},
            {"value": "B", "text": "Để đó đến khi có điều kiện rõ ràng hơn", "pole": "WAIT"},
        ],
    },
    {
        "id": 10,
        "dimension": "init",
        "text": "Trong lúc một hoạt động đang tạm trống, bạn thường:",
        "options": [
            {"value": "A", "text": "Hỏi xem còn phần nào mình hỗ trợ được", "pole": "INIT"},
            {"value": "B", "text": "Nghỉ một chút và đợi đầu việc rõ ràng", "pole": "WAIT"},
        ],
    },
    {
        "id": 11,
        "dimension": "init",
        "text": "Khi gặp một việc hơi mơ hồ, bạn thiên về:",
        "options": [
            {"value": "A", "text": "Bắt đầu gom thông tin rồi vừa làm vừa rõ dần", "pole": "INIT"},
            {"value": "B", "text": "Chưa đụng vào cho tới khi khung việc sáng hơn", "pole": "WAIT"},
        ],
    },
    {
        "id": 12,
        "dimension": "init",
        "text": "Khi nghe câu “ai rảnh hỗ trợ giúp phần này”, bạn thường:",
        "options": [
            {"value": "A", "text": "Hay phản ứng khá nhanh", "pole": "INIT"},
            {"value": "B", "text": "Chỉ tham gia khi có người gọi đích danh", "pole": "WAIT"},
        ],
    },
    {
        "id": 13,
        "dimension": "init",
        "text": "Khi bước vào một mảng mới nhưng thấy thú vị, bạn thường:",
        "options": [
            {"value": "A", "text": "Tự tìm hiểu trước khi được hướng dẫn kỹ", "pole": "INIT"},
            {"value": "B", "text": "Đợi có người giới thiệu khung rõ rồi mới vào", "pole": "WAIT"},
        ],
    },
    {
        "id": 14,
        "dimension": "init",
        "text": "Nếu kế hoạch chung vừa phát sinh chỗ trống, bạn thường:",
        "options": [
            {"value": "A", "text": "Tự đề xuất cách lấp chỗ trống đó", "pole": "INIT"},
            {"value": "B", "text": "Chờ người điều phối xử lý", "pole": "WAIT"},
        ],
    },
    # hum
    {
        "id": 15,
        "dimension": "hum",
        "text": "Trong một cuộc trao đổi, nếu người khác có lý hơn, bạn thường:",
        "options": [
            {"value": "A", "text": "Sẵn sàng đổi góc nhìn khá nhanh", "pole": "HUM"},
            {"value": "B", "text": "Muốn bảo vệ cách nhìn ban đầu đến cùng hơn", "pole": "SHOW"},
        ],
    },
    {
        "id": 16,
        "dimension": "hum",
        "text": "Khi một kết quả chung được khen, bạn nghiêng về cách nghĩ nào hơn:",
        "options": [
            {"value": "A", "text": "Đó là công của nhiều người cùng góp", "pole": "HUM"},
            {"value": "B", "text": "Phần nổi bật của mình nên được thấy rõ", "pole": "SHOW"},
        ],
    },
    {
        "id": 17,
        "dimension": "hum",
        "text": "Khi lỡ làm sai, bạn thường:",
        "options": [
            {"value": "A", "text": "Nhận phần sai trước rồi sửa sau", "pole": "HUM"},
            {"value": "B", "text": "Muốn nói rõ bối cảnh để mọi người hiểu mình", "pole": "SHOW"},
        ],
    },
    {
        "id": 18,
        "dimension": "hum",
        "text": "Trong một nhóm có nhiều người mạnh ý kiến, bạn thường:",
        "options": [
            {"value": "A", "text": "Tìm cách để nhịp trao đổi cân bằng hơn", "pole": "HUM"},
            {"value": "B", "text": "Đẩy mạnh góc nhìn của mình để không bị chìm", "pole": "SHOW"},
        ],
    },
    {
        "id": 19,
        "dimension": "hum",
        "text": "Khi một người hỏi điều khá cơ bản mà bạn đã biết rõ, bạn thường:",
        "options": [
            {"value": "A", "text": "Giải thích theo cách nhẹ nhàng, dễ hiểu", "pole": "HUM"},
            {"value": "B", "text": "Khó tránh cảm giác sốt ruột", "pole": "SHOW"},
        ],
    },
    {
        "id": 20,
        "dimension": "hum",
        "text": "Nếu một việc bạn cùng làm nhưng người khác được chú ý nhiều hơn, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn thấy ổn nếu kết quả chung tốt", "pole": "HUM"},
            {"value": "B", "text": "Dễ thấy thiếu công bằng nếu phần mình ít được nhắc", "pole": "SHOW"},
        ],
    },
    {
        "id": 21,
        "dimension": "hum",
        "text": "Khi mình biết nhiều hơn người khác về một chủ đề, bạn thường:",
        "options": [
            {"value": "A", "text": "Cố nói theo cách gần gũi để ai cũng theo được", "pole": "HUM"},
            {"value": "B", "text": "Giữ nguyên độ sâu của mình dù người khác có theo kịp hay không", "pole": "SHOW"},
        ],
    },
    # commit
    {
        "id": 22,
        "dimension": "commit",
        "text": "Bạn thường thấy dễ chịu hơn khi tuần của mình:",
        "options": [
            {"value": "A", "text": "Có vài mốc cố định để bám vào", "pole": "STEADY"},
            {"value": "B", "text": "Mở và linh hoạt tối đa", "pole": "FREE"},
        ],
    },
    {
        "id": 23,
        "dimension": "commit",
        "text": "Khi deadline còn khá xa, bạn thường:",
        "options": [
            {"value": "A", "text": "Chia nhỏ và làm dần từ sớm", "pole": "STEADY"},
            {"value": "B", "text": "Để gần hơn mới dồn lực", "pole": "FREE"},
        ],
    },
    {
        "id": 24,
        "dimension": "commit",
        "text": "Nếu ai đó đang tính đến sự có mặt đều đặn của bạn, bạn thường:",
        "options": [
            {"value": "A", "text": "Ghi nhớ và giữ chỗ từ trước", "pole": "STEADY"},
            {"value": "B", "text": "Để gần ngày rồi quyết định", "pole": "FREE"},
        ],
    },
    {
        "id": 25,
        "dimension": "commit",
        "text": "Khi phải xử lý nhiều việc nhỏ, bạn thích:",
        "options": [
            {"value": "A", "text": "Có checklist và đánh dấu hoàn thành", "pole": "STEADY"},
            {"value": "B", "text": "Giữ mở rồi xử lý theo cảm hứng/nhịp lúc đó", "pole": "FREE"},
        ],
    },
    {
        "id": 26,
        "dimension": "commit",
        "text": "Nếu đã lỡ nhận lời một việc dù ban đầu nói khá thoải mái, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn xem đó là trách nhiệm cần giữ", "pole": "STEADY"},
            {"value": "B", "text": "Có thể đổi nếu hoàn cảnh hoặc cảm xúc đổi", "pole": "FREE"},
        ],
    },
    {
        "id": 27,
        "dimension": "commit",
        "text": "Trong những nỗ lực kéo dài, bạn hợp với kiểu nào hơn:",
        "options": [
            {"value": "A", "text": "Giữ nhịp đều trong thời gian dài", "pole": "STEADY"},
            {"value": "B", "text": "Bùng lên theo từng đợt khi có hứng", "pole": "FREE"},
        ],
    },
    {
        "id": 28,
        "dimension": "commit",
        "text": "Trước một giai đoạn bận, bạn thường:",
        "options": [
            {"value": "A", "text": "Chủ động sắp thứ tự ưu tiên và chia thời gian", "pole": "STEADY"},
            {"value": "B", "text": "Để mọi thứ tới đâu xử lý tới đó", "pole": "FREE"},
        ],
    },
    # grow
    {
        "id": 29,
        "dimension": "grow",
        "text": "Khi chọn một việc để theo, bạn bị hút hơn bởi:",
        "options": [
            {"value": "A", "text": "Thứ khiến mình phải lớn lên thêm", "pole": "GROW"},
            {"value": "B", "text": "Thứ mình đã làm quen tay và ít rủi ro", "pole": "SETTLE"},
        ],
    },
    {
        "id": 30,
        "dimension": "grow",
        "text": "Sau khi đã làm ổn một môn hay một kỹ năng, bạn thường:",
        "options": [
            {"value": "A", "text": "Muốn đào sâu thêm xem còn lớp nào phía dưới", "pole": "GROW"},
            {"value": "B", "text": "Thường dừng ở mức đủ dùng", "pole": "SETTLE"},
        ],
    },
    {
        "id": 31,
        "dimension": "grow",
        "text": "Khi nhận một góp ý khó nghe nhưng có cơ sở, bạn nghiêng về:",
        "options": [
            {"value": "A", "text": "Xem đó như bản đồ để sửa mình", "pole": "GROW"},
            {"value": "B", "text": "Ưu tiên giữ tinh thần ổn trước", "pole": "SETTLE"},
        ],
    },
    {
        "id": 32,
        "dimension": "grow",
        "text": "Nếu còn chút thời gian trống quanh việc học, bạn thường:",
        "options": [
            {"value": "A", "text": "Hay đọc hoặc tìm hiểu thêm ngoài phần bắt buộc", "pole": "GROW"},
            {"value": "B", "text": "Thích nghỉ hoặc chỉ làm phần cần thiết", "pole": "SETTLE"},
        ],
    },
    {
        "id": 33,
        "dimension": "grow",
        "text": "Đứng trước một bài toán khá khó và chưa ra lời giải nhanh, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn hứng thú để bám tiếp", "pole": "GROW"},
            {"value": "B", "text": "Muốn chuyển sang thứ thực dụng hơn", "pole": "SETTLE"},
        ],
    },
    {
        "id": 34,
        "dimension": "grow",
        "text": "Với một kỹ năng mới chưa chắc dùng ngay, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn sẵn sàng đầu tư sớm", "pole": "GROW"},
            {"value": "B", "text": "Chờ thấy thật cần rồi mới học", "pole": "SETTLE"},
        ],
    },
    {
        "id": 35,
        "dimension": "grow",
        "text": "Khi nhìn lại bản thân, bạn thường nghĩ nhiều hơn tới:",
        "options": [
            {"value": "A", "text": "Phiên bản tiếp theo mình muốn trở thành", "pole": "GROW"},
            {"value": "B", "text": "Cách dùng tốt những gì mình đang có", "pole": "SETTLE"},
        ],
    },
    # care
    {
        "id": 36,
        "dimension": "care",
        "text": "Trong một môi trường chung, điều làm bạn thấy đáng giá hơn là:",
        "options": [
            {"value": "A", "text": "Có ai đó dễ hơn một chút nhờ sự có mặt của mình", "pole": "CARE"},
            {"value": "B", "text": "Mục tiêu cá nhân của mình đi lên rõ rệt", "pole": "SELF"},
        ],
    },
    {
        "id": 37,
        "dimension": "care",
        "text": "Khi thấy một người xung quanh có vẻ đang chật vật nhưng chưa nói ra, bạn thường:",
        "options": [
            {"value": "A", "text": "Có xu hướng hỏi thăm hoặc mở lời trước", "pole": "CARE"},
            {"value": "B", "text": "Đợi họ chủ động nếu thật sự cần", "pole": "SELF"},
        ],
    },
    {
        "id": 38,
        "dimension": "care",
        "text": "Trong một hoạt động nhóm, bạn thường chú ý hơn tới:",
        "options": [
            {"value": "A", "text": "Những người đang đứng hơi ngoài nhịp", "pole": "CARE"},
            {"value": "B", "text": "Phần việc hoặc nhóm lõi đang chạy chính", "pole": "SELF"},
        ],
    },
    {
        "id": 39,
        "dimension": "care",
        "text": "Nếu có một việc nhỏ, ít hào nhoáng nhưng hữu ích, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn sẵn sàng làm nếu nó giúp việc chung trôi hơn", "pole": "CARE"},
            {"value": "B", "text": "Thích việc có dấu ấn rõ ràng hơn", "pole": "SELF"},
        ],
    },
    {
        "id": 40,
        "dimension": "care",
        "text": "Khi biết một mẹo học hoặc thông tin hữu ích, bạn thường:",
        "options": [
            {"value": "A", "text": "Hay chia sẻ cho người khác khá tự nhiên", "pole": "CARE"},
            {"value": "B", "text": "Giữ lại, khi nào ai hỏi hoặc thật cần mới nói", "pole": "SELF"},
        ],
    },
    {
        "id": 41,
        "dimension": "care",
        "text": "Khi lịch bắt đầu dày lên, bạn thường:",
        "options": [
            {"value": "A", "text": "Vẫn cố chừa một phần năng lượng cho người khác", "pole": "CARE"},
            {"value": "B", "text": "Ưu tiên bảo toàn kế hoạch riêng của mình trước", "pole": "SELF"},
        ],
    },
    {
        "id": 42,
        "dimension": "care",
        "text": "Trong một môi trường có ý nghĩa, điều nào gần bạn hơn:",
        "options": [
            {"value": "A", "text": "Muốn góp vào trải nghiệm của con người trong đó", "pole": "CARE"},
            {"value": "B", "text": "Muốn kết quả tốt là đủ, không cần dính quá sâu vào phần con người", "pole": "SELF"},
        ],
    },
]

CSV_HEADERS = (
    ["timestamp", "name", "email", "overall_fit", "fit_level", "profile_title"]
    + [f"dim_{key}" for key in DIMENSIONS.keys()]
    + [f"q{q['id']}" for q in QUESTIONS]
)


def ensure_data_file() -> None:
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()


def normalize_answers(raw_answers) -> dict[str, str]:
    normalized = {}
    if isinstance(raw_answers, dict):
        for k, v in raw_answers.items():
            normalized[str(k)] = str(v).strip().upper()
    return normalized


def score_band(score: float) -> str:
    if score >= 85:
        return "Rất mạnh"
    if score >= 70:
        return "Khá rõ"
    if score >= 55:
        return "Trung bình khá"
    if score >= 40:
        return "Cần kiểm chứng"
    return "Thấp"


def fit_level_from_score(score: float) -> str:
    if score >= 85:
        return "Rất phù hợp"
    if score >= 70:
        return "Phù hợp"
    if score >= 55:
        return "Có tiềm năng"
    if score >= 40:
        return "Cần phỏng vấn sâu"
    return "Chưa phù hợp ở thời điểm hiện tại"


def interpret_dimension(key: str, score: float) -> str:
    meta = DIMENSIONS[key]
    if score >= 85:
        return meta["high"]
    if score >= 70:
        return meta["mid_high"]
    if score >= 55:
        return meta["mid"]
    if score >= 40:
        return meta["mid_low"]
    return meta["low"]


def build_profile_title(dim_scores: dict[str, float]) -> str:
    bond = dim_scores["bond"]
    init = dim_scores["init"]
    hum = dim_scores["hum"]
    commit = dim_scores["commit"]
    grow = dim_scores["grow"]
    care = dim_scores["care"]

    if grow >= 80 and commit >= 75 and hum >= 65:
        return "Trụ cột chuyên môn bền bỉ"
    if bond >= 75 and care >= 75 and hum >= 70:
        return "Người giữ nhịp cộng đồng"
    if init >= 80 and bond >= 65 and care >= 60:
        return "Người thúc đẩy tích cực"
    if grow >= 80 and care >= 75:
        return "Hạt nhân học thuật biết nâng đỡ"
    if hum >= 75 and commit >= 75:
        return "Điểm tựa đáng tin"
    return "Ứng viên có tiềm năng phát triển"


def build_strengths(dim_scores: dict[str, float]) -> list[str]:
    items = []
    if dim_scores["bond"] >= 70:
        items.append("Dễ tạo cảm giác thuộc về và có khả năng hòa nhập tập thể.")
    if dim_scores["init"] >= 70:
        items.append("Có xu hướng chủ động thấy việc và bắt đầu trước khi bị nhắc.")
    if dim_scores["hum"] >= 70:
        items.append("Phối hợp mềm, dễ lắng nghe và không quá nặng chuyện thể hiện.")
    if dim_scores["commit"] >= 70:
        items.append("Có độ ổn định và khả năng giữ nhịp tham gia lâu dài.")
    if dim_scores["grow"] >= 70:
        items.append("Có nội lực học thuật, ham học và tiềm năng phát triển chuyên môn.")
    if dim_scores["care"] >= 70:
        items.append("Có xu hướng để ý người khác và tạo giá trị cho môi trường xung quanh.")

    if not items:
        items.append("Chưa có trục nào thật sự vượt trội; cần đánh giá thêm qua phỏng vấn và trải nghiệm ngắn.")
    return items[:4]


def build_watchouts(dim_scores: dict[str, float]) -> list[str]:
    items = []
    for key, meta in DIMENSIONS.items():
        if dim_scores[key] < 50:
            items.append(meta["risk"])

    if dim_scores["grow"] >= 75 and dim_scores["bond"] < 55:
        items.append("Có thể mạnh về phát triển cá nhân nhưng chưa chắc chủ động gắn sâu với tập thể.")
    if dim_scores["bond"] >= 75 and dim_scores["commit"] < 55:
        items.append("Dễ tạo thiện cảm ban đầu nhưng cần kiểm chứng độ bền trong cam kết dài hơi.")
    if dim_scores["care"] >= 70 and dim_scores["commit"] < 55:
        items.append("Có tinh thần hỗ trợ nhưng cần xem khả năng duy trì đều đặn khi lịch cá nhân căng.")

    if not items:
        items.append("Không thấy rủi ro lớn nổi bật qua bài test; nên kiểm chứng bằng ví dụ thực tế trong phỏng vấn.")
    return items[:4]


def build_role_matches(dim_scores: dict[str, float]) -> list[str]:
    roles = []

    if dim_scores["grow"] >= 70 and dim_scores["commit"] >= 65:
        roles.append("Phù hợp với mảng học tập / chuyên môn / nghiên cứu.")
    if dim_scores["bond"] >= 65 and dim_scores["care"] >= 65:
        roles.append("Phù hợp với mảng hỗ trợ sinh viên / mentoring / gắn kết thành viên.")
    if dim_scores["init"] >= 70 and dim_scores["bond"] >= 60:
        roles.append("Phù hợp với mảng triển khai hoạt động / sự kiện / công việc cần xắn tay vào làm.")
    if dim_scores["hum"] >= 70 and dim_scores["commit"] >= 70:
        roles.append("Phù hợp với vai trò điều phối mềm / nội bộ / giữ nhịp nhóm.")
    if dim_scores["grow"] >= 75 and dim_scores["care"] >= 60:
        roles.append("Có thể phát triển theo hướng nòng cốt học thuật biết hỗ trợ người khác.")

    if not roles:
        roles.append("Nên bắt đầu ở vai trò thành viên trải nghiệm ngắn để quan sát độ phù hợp thực tế.")
    return roles[:4]


def build_interview_questions(dim_scores: dict[str, float]) -> list[str]:
    prompts = []

    ordered = sorted(dim_scores.items(), key=lambda x: x[1])
    for key, _ in ordered[:3]:
        prompts.append(DIMENSIONS[key]["interview"])

    if dim_scores["commit"] < 60:
        prompts.append("Trong 3-6 tháng bận nhất, em thường cắt hay giữ những cam kết dài hạn theo tiêu chí nào?")
    if dim_scores["grow"] < 60:
        prompts.append("Điều gì khiến em thật sự muốn giỏi lên ở một mảng nào đó, và em đã từng tự kéo mình đi xa thêm chưa?")
    if dim_scores["bond"] < 60:
        prompts.append("Em thích làm việc độc lập hay cùng một nhóm gắn bó hơn? Khi nào mỗi kiểu phát huy tốt nhất với em?")

    deduped = []
    seen = set()
    for p in prompts:
        if p not in seen:
            deduped.append(p)
            seen.add(p)
    return deduped[:5]


def build_summary(dim_scores: dict[str, float], overall_fit: float, fit_level: str) -> str:
    top_two = sorted(dim_scores.items(), key=lambda x: x[1], reverse=True)[:2]
    low_two = sorted(dim_scores.items(), key=lambda x: x[1])[:2]

    top_names = ", ".join(DIMENSIONS[k]["name"].lower() for k, _ in top_two)
    low_names = ", ".join(DIMENSIONS[k]["name"].lower() for k, _ in low_two)

    if overall_fit >= 85:
        prefix = "Ứng viên cho thấy mức phù hợp cao với môi trường cần vừa phát triển bản thân vừa gắn bó tập thể."
    elif overall_fit >= 70:
        prefix = "Ứng viên nhìn chung khá hợp với môi trường tập thể định hướng học thuật và đóng góp dài hạn."
    elif overall_fit >= 55:
        prefix = "Ứng viên có những tín hiệu tốt nhưng chưa đủ chắc; nên dùng phỏng vấn để kiểm chứng độ bền và động cơ tham gia."
    elif overall_fit >= 40:
        prefix = "Hồ sơ thể hiện sự phù hợp còn chưa rõ; cần trao đổi sâu hơn để tránh đánh giá vội."
    else:
        prefix = "Ở thời điểm hiện tại, mức phù hợp chưa cao nếu xét trên mặt bằng nhu cầu của một tập thể cần gắn bó và đóng góp bền."

    return (
        f"{prefix} Hai điểm sáng nổi bật nhất đang nằm ở {top_names}. "
        f"Hai vùng cần xem kỹ thêm là {low_names}."
    )


def calculate_profile(answers: dict[str, str]) -> dict:
    positive_counts = {key: 0 for key in DIMENSIONS.keys()}
    total_counts = {key: 0 for key in DIMENSIONS.keys()}

    for q in QUESTIONS:
        qid = str(q["id"])
        answer = answers.get(qid)
        if answer not in {"A", "B"}:
            raise ValueError(f"Câu {qid} chưa được trả lời hợp lệ.")

        selected = next(opt for opt in q["options"] if opt["value"] == answer)
        dim = q["dimension"]
        total_counts[dim] += 1
        if selected["pole"] == DIMENSIONS[dim]["desired"]:
            positive_counts[dim] += 1

    dimensions = {}
    overall_fit = 0.0
    dim_scores = {}

    for key, meta in DIMENSIONS.items():
        raw = positive_counts[key]
        total = total_counts[key]
        score = round((raw / total) * 100, 1) if total else 0.0
        dim_scores[key] = score
        overall_fit += score * (meta["weight"] / 100)

        dimensions[key] = {
            "name": meta["name"],
            "score": score,
            "raw_positive": raw,
            "total_questions": total,
            "band": score_band(score),
            "note": interpret_dimension(key, score),
        }

    overall_fit = round(overall_fit, 1)
    fit_level = fit_level_from_score(overall_fit)
    profile_title = build_profile_title(dim_scores)

    return {
        "overall_fit": overall_fit,
        "fit_level": fit_level,
        "profile_title": profile_title,
        "summary": build_summary(dim_scores, overall_fit, fit_level),
        "dimensions": dimensions,
        "strengths": build_strengths(dim_scores),
        "watchouts": build_watchouts(dim_scores),
        "role_matches": build_role_matches(dim_scores),
        "interview_questions": build_interview_questions(dim_scores),
        "dimension_scores": dim_scores,
    }


def save_response(name: str, email: str, answers: dict[str, str], result: dict) -> None:
    ensure_data_file()

    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "name": name,
        "email": email,
        "overall_fit": result["overall_fit"],
        "fit_level": result["fit_level"],
        "profile_title": result["profile_title"],
    }

    for key in DIMENSIONS.keys():
        row[f"dim_{key}"] = result["dimension_scores"][key]

    for q in QUESTIONS:
        row[f"q{q['id']}"] = answers[str(q["id"])]

    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writerow(row)


def aggregate_stats() -> dict:
    if not os.path.exists(DATA_FILE):
        return {
            "total_submissions": 0,
            "average_overall_fit": 0,
            "fit_distribution": [],
            "average_dimensions": [],
            "top_profiles": [],
        }

    total = 0
    overall_sum = 0.0
    fit_counter = Counter()
    profile_counter = Counter()
    dim_sums = {key: 0.0 for key in DIMENSIONS.keys()}

    with open(DATA_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                overall_fit = float(row.get("overall_fit", 0))
            except ValueError:
                overall_fit = 0

            total += 1
            overall_sum += overall_fit
            fit_counter[row.get("fit_level", "Không rõ")] += 1
            profile_counter[row.get("profile_title", "Không rõ")] += 1

            for key in DIMENSIONS.keys():
                try:
                    dim_sums[key] += float(row.get(f"dim_{key}", 0))
                except ValueError:
                    pass

    if total == 0:
        return {
            "total_submissions": 0,
            "average_overall_fit": 0,
            "fit_distribution": [],
            "average_dimensions": [],
            "top_profiles": [],
        }

    return {
        "total_submissions": total,
        "average_overall_fit": round(overall_sum / total, 1),
        "fit_distribution": [
            {
                "label": label,
                "count": count,
                "percent": round((count / total) * 100, 1),
            }
            for label, count in fit_counter.most_common()
        ],
        "average_dimensions": [
            {
                "name": DIMENSIONS[key]["name"],
                "score": round(dim_sums[key] / total, 1),
            }
            for key in DIMENSIONS.keys()
        ],
        "top_profiles": [
            {
                "label": label,
                "count": count,
                "percent": round((count / total) * 100, 1),
            }
            for label, count in profile_counter.most_common(5)
        ],
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/questions", methods=["GET"])
def api_questions():
    public_questions = []
    for q in QUESTIONS:
        public_questions.append(
            {
                "id": q["id"],
                "text": q["text"],
                "options": [{"value": opt["value"], "text": opt["text"]} for opt in q["options"]],
            }
        )
    return jsonify({"questions": public_questions})


@app.route("/api/submit", methods=["POST"])
def api_submit():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    answers = normalize_answers(payload.get("answers", {}))

    missing = [str(q["id"]) for q in QUESTIONS if answers.get(str(q["id"])) not in {"A", "B"}]
    if missing:
        return jsonify({"error": f"Bạn chưa trả lời đủ. Thiếu các câu: {', '.join(missing)}"}), 400

    try:
        result = calculate_profile(answers)
        save_response(name, email, answers, result)
        return jsonify({"message": "Nộp bài thành công", "result": result})
    except Exception as e:
        return jsonify({"error": f"Lỗi xử lý dữ liệu: {str(e)}"}), 500


@app.route("/api/stats", methods=["GET"])
def api_stats():
    return jsonify(aggregate_stats())


if __name__ == "__main__":
    ensure_data_file()
    app.run(host="127.0.0.1", port=5000, debug=True)